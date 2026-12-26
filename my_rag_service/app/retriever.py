"""
===============================================================================
ЭТАП 3: Гибридный поиск (BM25 + Матрица векторов Cosine + RRF + i < j dedup)
===============================================================================
Зачем нужен этот файл?
  Поиск (Retrieval) — это ~70% качества всего RAG-сервиса.
  Здесь соединяются почти все фундаментальные темы курса «Поколение Python»:
    1. Словари (dict) и инвертированный индекс → BM25 (поиск точных терминов и кодов вроде ERR_429).
    2. Матрица N×D и скалярное произведение → Косинусное сходство (поиск по смыслу и синонимам).
    3. Верхний треугольник матрицы (i < j) → Поиск почти-дубликатов среди чанков вдвое быстрее!
    4. Формула RRF = 1 / (k + rank) → Объединение BM25 и Cosine без конфликта разных шкал.
    5. Множества (set) → Мгновенная дедупликация ID и фильтрация по роли доступа (RBAC).
    6. Бюджет токенов → Берём только столько чанков, сколько поместится в лимит окна LLM.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from app.ingest import ChunkRecord, embed_text, tokenize


@dataclass(frozen=True)
class RetrievedChunk:
    """Чанк вместе с прозрачной расшифровкой всех его оценок (BM25, Cosine, RRF)."""

    record: ChunkRecord
    bm25_score: float
    cosine_score: float
    rrf_score: float


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    Косинусное сходство двух векторов: (a · b) / (||a|| * ||b||).
    Диапазон значений: от -1.0 до +1.0 (для неотрицательных векторов — от 0.0 до 1.0).
    Если векторы уже L2-нормализованы (длина = 1), знаменатель равен 1.0.
    """
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def find_near_duplicate_pairs(
    embeddings_matrix: list[list[float]],
    chunk_ids: list[str],
    threshold: float = 0.96,
) -> list[tuple[str, str, float]]:
    """
    НАГЛЯДНЫЙ ПРИМЕР ИЗ МОДУЛЯ 4.4–4.5 (МАТРИЦЫ И ВЕРХНИЙ ТРЕУГОЛЬНИК i < j)!

    `embeddings_matrix` — это матрица N×D (N строк-чанков, D столбцов-координат).
    Чтобы найти дубликаты среди N чанков, нам нужна матрица попарных сходств N×N.
    Поскольку cos(i, j) == cos(j, i), а cos(i, i) == 1.0 всегда, мы перебираем
    ТОЛЬКО верхний треугольник: `for j in range(i + 1, n)` (условие i < j).
    Это сокращает число сравнений с N² до N*(N-1)/2 — более чем вдвое!
    """
    n = len(embeddings_matrix)
    duplicates: list[tuple[str, str, float]] = []
    for i in range(n):
        for j in range(i + 1, n):  # <--- вот оно, условие i < j из задач с четвертями!
            sim = cosine_similarity(embeddings_matrix[i], embeddings_matrix[j])
            if sim >= threshold:
                duplicates.append((chunk_ids[i], chunk_ids[j], round(sim, 4)))
    return duplicates


def estimate_tokens(text: str) -> int:
    """
    Грубая, но практичная оценка числа токенов для русского текста.
    НЮАНС: в русском языке 1 слово ≈ 1.8–2.2 токена (в английском ~1.3).
    """
    return max(1, int(len(text.split()) * 2.0))


class HybridRetriever:
    """
    Гибридный поисковик: BM25 + Vector Cosine + RRF + RBAC + Дедупликация + Бюджет токенов.
    """

    def __init__(self, chunks: list[ChunkRecord], rrf_k: int = 60) -> None:
        self.chunks = chunks
        self.rrf_k = rrf_k

        # Предвычисляем структуры для быстрого BM25:
        # 1) Список токенов и частоты слов (Counter) для каждого документа
        self._doc_tokens: list[list[str]] = [tokenize(c.text) for c in chunks]
        self._doc_tf: list[Counter[str]] = [Counter(toks) for toks in self._doc_tokens]
        self._avg_dl: float = (
            sum(len(t) for t in self._doc_tokens) / len(self._doc_tokens)
            if self._doc_tokens
            else 1.0
        )

        # 2) Инвертированный индекс: слово -> в скольких документах встречается (DF)
        self._df: Counter[str] = Counter()
        for tf in self._doc_tf:
            for word in tf.keys():
                self._df[word] += 1

        # 3) Матрица эмбеддингов N×D (каждая строка — вектор одного чанка)
        self.embeddings_matrix: list[list[float]] = [c.embedding for c in chunks]

    def _allowed_for_role(self, chunk: ChunkRecord, role: str) -> bool:
        """
        Проверка прав доступа (RBAC):
          - 'admin' видит всё (и 'user', и 'admin').
          - 'user' видит только документы с access_role == 'user'.
        """
        if role == "admin":
            return True
        return chunk.access_role == "user"

    def _bm25_score(self, query_tokens: list[str], doc_idx: int, k1: float = 1.5, b: float = 0.75) -> float:
        """
        Классическая формула Okapi BM25:
          - Редкие слова (например, 'err_429', 'deepcopy') получают большой IDF-вес.
          - Частые слова ('как', 'для') получают малый вес.
          - Длинные документы не получают незаслуженного преимущества (параметр b).
        """
        n_docs = len(self.chunks)
        if n_docs == 0 or not query_tokens:
            return 0.0

        tf_map = self._doc_tf[doc_idx]
        dl = len(self._doc_tokens[doc_idx])
        score = 0.0

        for term in set(query_tokens):
            freq = tf_map.get(term, 0)
            if freq == 0:
                continue
            df = self._df.get(term, 0)
            # IDF с защитой от нуля и отрицательных значений
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            denom = freq + k1 * (1.0 - b + b * (dl / self._avg_dl))
            score += idf * (freq * (k1 + 1.0)) / denom

        return score

    def search(
        self,
        query: str,
        role: str = "user",
        top_k: int = 3,
        min_relevance: float = 0.015,
        max_context_tokens: int = 260,
    ) -> list[RetrievedChunk]:
        """
        Выполняет полный гибридный поиск:
          1. Фильтрует чанки по роли пользователя (RBAC).
          2. Строит рейтинг #1 по BM25 (точные слова) и рейтинг #2 по Cosine (смысл).
          3. Склеивает оба рейтинга по позициям формулой RRF = 1 / (k + rank).
          4. Отбрасывает шум ниже порога релевантности (защита от галлюцинаций!).
          5. Убирает дубли через set() и соблюдает бюджет токенов.
        """
        if not self.chunks or not query.strip():
            return []

        q_tokens = tokenize(query)
        q_vec = embed_text(query)

        # Берём только индексы чанков, доступных для текущей роли
        allowed_indices = [
            idx for idx, chunk in enumerate(self.chunks) if self._allowed_for_role(chunk, role)
        ]
        if not allowed_indices:
            return []

        bm25_scores: dict[int, float] = {}
        cosine_scores: dict[int, float] = {}

        for idx in allowed_indices:
            bm25_scores[idx] = self._bm25_score(q_tokens, idx)
            cosine_scores[idx] = cosine_similarity(q_vec, self.embeddings_matrix[idx])

        # Ранжируем отдельно по BM25 и отдельно по Cosine (1-е место, 2-е место, ...)
        bm25_ranked = sorted(
            [idx for idx in allowed_indices if bm25_scores[idx] > 0.0],
            key=lambda i: bm25_scores[i],
            reverse=True,
        )
        cos_ranked = sorted(
            [idx for idx in allowed_indices if cosine_scores[idx] > 0.12],
            key=lambda i: cosine_scores[i],
            reverse=True,
        )

        # RRF (Reciprocal Rank Fusion): складываем 1 / (rrf_k + rank)
        # ПОЧЕМУ RRF, а не `bm25 + cosine`?
        # У BM25 шкала 0..15, у Cosine 0..1. При прямом сложении BM25 раздавил бы Cosine.
        # Ранги (1, 2, 3...) всегда в одной шкале!
        rrf_scores: dict[int, float] = {}
        for rank, idx in enumerate(bm25_ranked, start=1):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (self.rrf_k + rank)
        for rank, idx in enumerate(cos_ranked, start=1):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (self.rrf_k + rank)

        # Фильтруем кандидатов: требуем реальную близость (или точные слова, или сильный косинус)
        candidates = sorted(rrf_scores.keys(), key=lambda i: rrf_scores[i], reverse=True)

        selected: list[RetrievedChunk] = []
        seen_ids: set[str] = set()
        used_tokens = 0

        for idx in candidates:
            chunk = self.chunks[idx]
            if chunk.chunk_id in seen_ids:
                continue

            bm25_val = bm25_scores[idx]
            cos_val = cosine_scores[idx]
            rrf_val = rrf_scores[idx]

            # Считаем, сколько уникальных слов запроса реально нашлось в чанке
            matched = set(q_tokens) & set(self._doc_tf[idx].keys())
            has_tech_match = any(any(ch.isdigit() or ("a" <= ch <= "z") for ch in w) for w in matched)

            # Порог релевантности (защита от ложных срабатываний на одном случайном слове):
            # Чанк принимается, если:
            #   1) есть сильное смысловое сходство (cos >= 0.48), ИЛИ
            #   2) оба сигнала подтверждают тему (cos >= 0.25 и bm25 >= 1.2), ИЛИ
            #   3) точный тех-термин (ERR_429 / deepcopy / Pydantic) или >= 2 совпавших слова.
            is_relevant = (
                (cos_val >= 0.48)
                or (cos_val >= 0.25 and bm25_val >= 1.2)
                or (bm25_val >= 2.0 and (len(matched) >= 2 or has_tech_match))
            )
            if rrf_val < min_relevance or not is_relevant:
                continue

            chunk_tokens = estimate_tokens(chunk.text)
            if selected and (used_tokens + chunk_tokens > max_context_tokens):
                continue

            seen_ids.add(chunk.chunk_id)
            used_tokens += chunk_tokens
            selected.append(
                RetrievedChunk(
                    record=chunk,
                    bm25_score=round(bm25_val, 4),
                    cosine_score=round(cos_val, 4),
                    rrf_score=round(rrf_val, 5),
                )
            )
            if len(selected) >= top_k:
                break

        return selected
