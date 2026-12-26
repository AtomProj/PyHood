"""
===============================================================================
ЭТАП 1 (часть А): 12-Factor Конфигурация и безопасное чтение файла .env
===============================================================================
Зачем нужен этот файл?
  Код сервиса одинаков на ноутбуке и на боевом сервере, а настройки (API-ключ,
  имя модели, путь к БД, лимиты) меняются в зависимости от окружения.
  Главное правило безопасности: секреты НИКОГДА не пишут прямо в .py-файлах —
  их хранят в файле .env (который внесён в .gitignore) и читают через os.getenv().

Связь с PyHood:
  - Модуль «Проект» → урок 1 (Контракт данных и .env-конфиг)
  - Модуль 17 (Работа с файлами): безопасное чтение через `with open()`
  - Модуль 12 (Decimal): хранение цен за токены в Decimal, а НЕ в float!
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


# Корень проекта (папка my_rag_service/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_dotenv_file(env_path: Path) -> None:
    """
    Читает файл .env и записывает пары KEY=VALUE в os.environ,
    если переменная ещё не задана системой (например, через Docker -e).

    Почему мы написали это вручную, без внешней библиотеки?
    Во-первых, здесь всего 15 строк чистого Python — вы видите «под капотом»,
    как работает python-dotenv. Во-вторых, сервис работает без лишних зависимостей.
    """
    if not env_path.exists():
        return

    # `with open(...)` гарантирует закрытие файла даже при ошибке (Модуль 17 PyHood)
    with env_path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            # Пропускаем пустые строки и комментарии (# ...)
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            # setdefault НЕ перезаписывает уже заданные переменные окружения ОС/Docker
            os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    """
    Неизменяемый (frozen=True) объект настроек сервиса.

    ПОДВОДНЫЙ КАМЕНЬ (ловушка из PyHood):
    Если хранить настройки в обычном глобальном словаре DEFAULT_CONFIG,
    кто-то случайно может мутировать его (config["top_k"] = 999), и настройки
    «протекут» ко всем пользователям. `frozen=True` запрещает случайные правки!
    """

    llm_mode: str
    llm_api_key: str
    llm_base_url: str
    llm_model: str

    sqlite_db_path: Path
    docs_dir: Path

    chunk_size_words: int
    chunk_overlap_words: int

    default_top_k: int
    min_relevance_score: float
    max_context_tokens: int
    agent_max_steps: int

    cache_max_size: int
    rate_limit_per_min: int

    # ВАЖНО: цены храним в Decimal, чтобы избежать ошибок float вроде 0.1 + 0.2 != 0.3
    price_per_1k_input_usd: Decimal
    price_per_1k_output_usd: Decimal

    def safe_summary(self) -> dict[str, object]:
        """Возвращает настройки для логов, скрывая секретный API-ключ."""
        masked = "***" if self.llm_api_key and self.llm_api_key != "replace-with-your-secret-key" else "<local-no-key>"
        return {
            "llm_mode": self.llm_mode,
            "llm_model": self.llm_model,
            "llm_api_key": masked,
            "sqlite_db_path": str(self.sqlite_db_path),
            "default_top_k": self.default_top_k,
            "cache_max_size": self.cache_max_size,
            "rate_limit_per_min": self.rate_limit_per_min,
        }


def _resolve_path(raw: str) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (PROJECT_ROOT / p)


def load_settings(env_file: Path | None = None) -> Settings:
    """Загружает .env (если есть) и собирает типизированный объект Settings."""
    load_dotenv_file(env_file or (PROJECT_ROOT / ".env"))

    return Settings(
        llm_mode=os.getenv("LLM_MODE", "local").strip().lower(),
        llm_api_key=os.getenv("LLM_API_KEY", "").strip(),
        llm_base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/"),
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini").strip(),
        sqlite_db_path=_resolve_path(os.getenv("SQLITE_DB_PATH", "data/knowledge.db")),
        docs_dir=_resolve_path(os.getenv("DOCS_DIR", "data/docs")),
        chunk_size_words=int(os.getenv("CHUNK_SIZE_WORDS", "55")),
        chunk_overlap_words=int(os.getenv("CHUNK_OVERLAP_WORDS", "12")),
        default_top_k=int(os.getenv("DEFAULT_TOP_K", "3")),
        min_relevance_score=float(os.getenv("MIN_RELEVANCE_SCORE", "0.015")),
        max_context_tokens=int(os.getenv("MAX_CONTEXT_TOKENS", "260")),
        agent_max_steps=int(os.getenv("AGENT_MAX_STEPS", "4")),
        cache_max_size=int(os.getenv("CACHE_MAX_SIZE", "64")),
        rate_limit_per_min=int(os.getenv("RATE_LIMIT_PER_MIN", "20")),
        price_per_1k_input_usd=Decimal(os.getenv("PRICE_PER_1K_INPUT_USD", "0.00015")),
        price_per_1k_output_usd=Decimal(os.getenv("PRICE_PER_1K_OUTPUT_USD", "0.00060")),
    )
