"""
===============================================================================
ЭТАП 2: Индексация документов, Чанкинг с перекрытием (overlap) и SQLite
===============================================================================
Зачем нужен этот файл?
  Нейросеть не умеет читать файлы с вашего диска. Чтобы она могла отвечать по
  вашим конспектам, мы заранее выполняем пайплайн индексации (Ingestion):
    1. Читаем .md/.txt файлы из папки data/docs/ через `with open()`.
    2. Определяем права доступа документа (access_role: user или admin).
    3. Режем текст на осмысленные чанки (окно слов + перекрытие overlap),
       чтобы не разорвать важный факт ровно на стыке двух абзацев.
    4. Превращаем каждый чанк в числовой вектор смысла (эмбеддинг).
    5. Сохраняем в SQLite с защитой от дублей (по sha256-хешу контента).

Почему SQLite?
  До ~10–20 тысяч чанков встроенный в Python SQLite идеален: не нужен отдельный
  сервер БД, данные переживают перезапуск программы, а файл knowledge.db легко
  скопировать. Когда чанков станет 100k+, тот же интерфейс переносят на Qdrant/pgvector.

Связь с PyHood:
  - Модуль 17: потоковое чтение файлов `with open(..., encoding="utf-8")`
  - Модуль 10: словари метаданных (создаём НОВЫЙ dict для каждого чанка!)
  - Модуль «Продв+»: урок `eng-json-sqlite-store` (SQLite + JSON)
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


# Размерность нашего локального учебного вектора (в продакшне: 384, 768 или 1536)
# 128 координат достаточно, чтобы свести к минимуму случайные хеш-коллизии слов вне базы!
EMBEDDING_DIM = 128

# Мини-карта смысловых синонимов (концептов) для локального офлайн-эмбеддера.
# Зачем это в учебном проекте?
# В реальном сервисе синонимы понимает нейросеть-эмбеддер (например, text-embedding-3-small).
# Чтобы наш проект честно демонстрировал РАЗНИЦУ между BM25 (точные слова) и
# векторным поиском (смысл/синонимы) прямо офлайн без платного ключа, мы проецируем
# группы синонимов в общие координаты вектора!
CONCEPT_CLUSTERS: list[tuple[str, ...]] = [
    ("словар", "dict", "вложен", "объедин", "слиян", "merge", "deepcopy", "копир", "ссылк", "конфиг"),
    ("матриц", "строк", "столбц", "индекс", "треугольник", "диагонал", "эмбеддинг", "дубликат"),
    ("чанк", "chunk", "перекрыт", "overlap", "нарез", "абзац", "фрагмент", "токен"),
    ("поиск", "rag", "bm25", "rrf", "вектор", "косинус", "ранг", "гибрид", "синоним"),
    ("агент", "react", "инструмент", "tool", "безопасн", "guardrail", "injection", "eval", "памят", "system"),
    ("тариф", "подписк", "цен", "стоимост", "лиценз", "скидк", "рубл", "покупк", "оплат", "pro"),
    ("биллинг", "денег", "деньг", "decimal", "float", "копейк", "округл", "точн", "расчет", "расчёт"),
    ("ошибк", "код", "http", "422", "429", "503", "403", "лимит", "квот", "retry", "повтор", "валидац", "проверк", "полей", "pydantic"),
    ("админ", "admin", "регламент", "ротац", "аварийн", "секрет", "ключ", "env", "перезапуск", "docker"),
]


def tokenize(text: str) -> list[str]:
    """Разбивает текст на слова в нижнем регистре (поддерживает кириллицу, латиницу, цифры и _)."""
    return re.findall(r"[a-zA-Zа-яА-ЯёЁ0-9_]+", text.lower())


def embed_text(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """
    Превращает произвольный текст в L2-нормализованный числовой вектор длины `dim`.

    Как это работает «под капотом»:
      - Первые len(CONCEPT_CLUSTERS) координат отвечают за смысловые кластеры
        (например, «подписка» и «тариф» попадают в одну координату!).
      - Остальные координаты заполняются хешированием стемов слов (feature hashing).
      - В конце делим вектор на его длину ||v|| (L2-нормализация): тогда длина
        каждого вектора равна 1.0, и косинусное сходство сводится к скалярному произведению!
    """
    vec = [0.0] * dim
    tokens = tokenize(text)
    if not tokens:
        return vec

    n_concepts = len(CONCEPT_CLUSTERS)
    for tok in tokens:
        # 1) Смысловые кластеры (дают высокий вес синонимам)
        for c_idx, stems in enumerate(CONCEPT_CLUSTERS):
            if any(tok.startswith(stem) or stem in tok for stem in stems):
                vec[c_idx] += 2.5

        # 2) Хеш-признаки слова (для остальных координат)
        h = int(hashlib.md5(tok[:6].encode("utf-8")).hexdigest(), 16)
        bucket = n_concepts + (h % (dim - n_concepts))
        vec[bucket] += 1.0

    # L2-нормализация вектора: v_norm = v / sqrt(sum(x^2))
    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0:
        vec = [round(x / norm, 6) for x in vec]
    return vec


@dataclass(frozen=True)
class ChunkRecord:
    """Один чанк, загруженный из SQLite."""

    chunk_id: str
    content_hash: str
    source: str
    section: str
    access_role: str
    text: str
    meta: dict[str, object]
    embedding: list[float]


def parse_markdown_sections(raw_text: str) -> tuple[str, list[tuple[str, str]]]:
    """
    Парсит простой YAML-заголовок (`access_role: admin`) и разбивает Markdown
    на пары (заголовок_раздела, текст_раздела).
    """
    access_role = "user"
    body = raw_text

    # Проверяем наличие frontmatter вида:
    # ---
    # access_role: admin
    # ---
    fm_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", raw_text, flags=re.S)
    if fm_match:
        fm_text = fm_match.group(1)
        body = raw_text[fm_match.end() :]
        for line in fm_text.splitlines():
            if line.strip().startswith("access_role:"):
                access_role = line.split(":", 1)[1].strip().lower()

    sections: list[tuple[str, str]] = []
    current_title = "Общее"
    current_lines: list[str] = []

    for line in body.splitlines():
        if line.startswith("## "):
            if current_lines:
                text = "\n".join(current_lines).strip()
                if text:
                    sections.append((current_title, text))
                current_lines = []
            current_title = line[3:].strip()
        elif line.startswith("# "):
            # Главный заголовок файла запоминаем как базовый, если секций ещё не было
            if not sections and not current_lines:
                current_title = line[2:].strip()
        else:
            current_lines.append(line)

    if current_lines:
        text = "\n".join(current_lines).strip()
        if text:
            sections.append((current_title, text))

    return access_role, sections


def split_with_overlap(text: str, size_words: int = 55, overlap_words: int = 12) -> Iterator[str]:
    """
    Генератор (yield!), который режет текст на куски по `size_words` слов
    с перекрытием `overlap_words`.

    ПОЧЕМУ ГЕНЕРАТОР (`yield`)?
      Он не держит сразу все куски гигантского файла в оперативной памяти —
      отдаёт чанки по одному (см. урок `eng-generators-yield` в PyHood).

    ПОЧЕМУ OVERLAP?
      Если шаг step = size_words - overlap_words, то последние 12 слов чанка #1
      повторятся в начале чанка #2. Факт на границе не будет разорван!
    """
    words = text.split()
    if not words:
        return
    if len(words) <= size_words:
        yield " ".join(words)
        return

    step = max(1, size_words - overlap_words)
    start = 0
    while start < len(words):
        piece = words[start : start + size_words]
        yield " ".join(piece)
        if start + size_words >= len(words):
            break
        start += step


def init_db(db_path: Path) -> sqlite3.Connection:
    """Создаёт файл SQLite (и родительскую папку) + таблицу chunks, если её нет."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            chunk_id      TEXT PRIMARY KEY,
            content_hash  TEXT UNIQUE NOT NULL,
            source        TEXT NOT NULL,
            section       TEXT NOT NULL,
            access_role   TEXT NOT NULL DEFAULT 'user',
            text          TEXT NOT NULL,
            meta_json     TEXT NOT NULL,
            embedding_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def ingest_directory(
    docs_dir: Path,
    db_path: Path,
    chunk_size_words: int = 55,
    chunk_overlap_words: int = 12,
) -> dict[str, int]:
    """
    Индексирует все .md и .txt файлы из `docs_dir` в SQLite `db_path`.

    ИДЕМПОТЕНТНОСТЬ (важнейший принцип инжеста!):
      Для каждого чанка мы считаем sha256 от (source + section + text).
      В таблице поле `content_hash` имеет ограничение UNIQUE, а вставка идёт через
      `INSERT OR IGNORE`. Поэтому повторный запуск скрипта НЕ удвоит базу!
    """
    conn = init_db(db_path)
    inserted = 0
    skipped = 0

    try:
        # Узнаём текущий счётчик чанков, чтобы присваивать понятные ID: c1, c2, c3...
        cur = conn.execute("SELECT COUNT(*) FROM chunks")
        next_num = int(cur.fetchone()[0]) + 1

        files = sorted(
            [p for p in docs_dir.iterdir() if p.is_file() and p.suffix.lower() in (".md", ".txt")]
        )

        for file_path in files:
            with file_path.open("r", encoding="utf-8") as f:
                raw_text = f.read()

            access_role, sections = parse_markdown_sections(raw_text)

            for sec_idx, (sec_title, sec_body) in enumerate(sections, start=1):
                for part_idx, chunk_text in enumerate(
                    split_with_overlap(sec_body, chunk_size_words, chunk_overlap_words),
                    start=1,
                ):
                    # Добавляем заголовок раздела в текст чанка, чтобы поиск видел контекст!
                    full_text = f"{sec_title}. {chunk_text}"
                    digest = hashlib.sha256(
                        f"{file_path.name}|{sec_title}|{access_role}|{full_text}".encode("utf-8")
                    ).hexdigest()

                    # Проверяем, нет ли уже такого чанка в БД
                    exists = conn.execute(
                        "SELECT 1 FROM chunks WHERE content_hash = ?", (digest,)
                    ).fetchone()
                    if exists:
                        skipped += 1
                        continue

                    chunk_id = f"c{next_num}"
                    next_num += 1

                    # ЛОВУШКА из PyHood (Модуль 10): создаём НОВЫЙ словарь meta для каждого чанка,
                    # а не переиспользуем один общий dict, иначе все чанки получат последние значения!
                    meta = {
                        "source": file_path.name,
                        "section_index": sec_idx,
                        "part_index": part_idx,
                        "word_count": len(full_text.split()),
                        "access_role": access_role,
                    }
                    vector = embed_text(full_text)

                    conn.execute(
                        """
                        INSERT OR IGNORE INTO chunks
                        (chunk_id, content_hash, source, section, access_role, text, meta_json, embedding_json)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            chunk_id,
                            digest,
                            file_path.name,
                            sec_title,
                            access_role,
                            full_text,
                            json.dumps(meta, ensure_ascii=False),
                            json.dumps(vector),
                        ),
                    )
                    inserted += 1

        conn.commit()
        total = int(conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0])
    finally:
        conn.close()

    return {"inserted": inserted, "skipped": skipped, "total": total}


def load_all_chunks(db_path: Path) -> list[ChunkRecord]:
    """Загружает все проиндексированные чанки из SQLite."""
    if not db_path.exists():
        return []
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            """
            SELECT chunk_id, content_hash, source, section, access_role, text, meta_json, embedding_json
            FROM chunks
            ORDER BY LENGTH(chunk_id), chunk_id
            """
        ).fetchall()
    finally:
        conn.close()

    records: list[ChunkRecord] = []
    for row in rows:
        records.append(
            ChunkRecord(
                chunk_id=row[0],
                content_hash=row[1],
                source=row[2],
                section=row[3],
                access_role=row[4],
                text=row[5],
                meta=json.loads(row[6]),
                embedding=json.loads(row[7]),
            )
        )
    return records


if __name__ == "__main__":
    # Позволяет запустить индексацию вручную командой: python3 -m app.ingest
    from app.config import load_settings

    cfg = load_settings()
    stats = ingest_directory(
        docs_dir=cfg.docs_dir,
        db_path=cfg.sqlite_db_path,
        chunk_size_words=cfg.chunk_size_words,
        chunk_overlap_words=cfg.chunk_overlap_words,
    )
    print(f"[INGEST OK] inserted={stats['inserted']} skipped={stats['skipped']} total={stats['total']}")
