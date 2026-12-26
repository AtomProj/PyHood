"""
===============================================================================
ЭТАП 1 (часть Б): Контракт данных и Fail-Fast валидация (Pydantic v2)
===============================================================================
Зачем нужен этот файл?
  Нейросеть (LLM) стоит денег и работает медленно (секунды).
  Поэтому на входе в сервис стоит строгий «таможенный контроль»:
  - Если клиент прислал пустую строку query="" или пробелы "   " → отказ за 0.1 мс (HTTP 422).
  - Если клиент прислал top_k=500 → отказ за 0.1 мс (иначе окно LLM переполнится).
  - Если клиент прислал неизвестную роль role="superhacker" → отказ за 0.1 мс.

  Такой принцип называется Fail-Fast (ранний отказ): лучше мгновенно и вежливо
  отклонить некорректный запрос, чем тащить мусор в базу данных и LLM.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class AskRequest(BaseModel):
    """
    Контракт ВХОДЯЩЕГО JSON-запроса на эндпоинт POST /ask.

    Пример валидного JSON:
        {
          "user_id": "student_1",
          "role": "user",
          "query": "Как объединить вложенные словари без потери полей?",
          "top_k": 3
        }
    """

    user_id: str = Field(
        default="guest",
        min_length=1,
        max_length=64,
        description="Идентификатор пользователя (нужен для Rate Limit и памяти диалога).",
    )
    role: Literal["user", "admin"] = Field(
        default="user",
        description="Роль доступа: 'user' видит общие документы, 'admin' — ещё и закрытый регламент.",
    )
    query: str = Field(
        ...,
        min_length=2,
        max_length=1000,
        description="Текст вопроса к базе знаний или агенту (ограничен 1000 символами от DoS по токенам).",
    )
    top_k: int = Field(
        default=3,
        ge=1,
        le=5,
        description="Сколько лучших чанков искать в RAG (строго от 1 до 5, чтобы не раздувать промпт).",
    )

    @field_validator("user_id", "query")
    @classmethod
    def strip_and_reject_blank(cls, value: str) -> str:
        """
        Убираем пробелы по краям через .strip() и проверяем, что текст не стал пустым.
        НЮАНС: без этого валидатора строка из 5 пробелов "     " прошла бы min_length=2!
        """
        cleaned = value.strip()
        if len(cleaned) < 2 and value != "guest":
            # Для короткого user_id (например, "u1") хватит 1 символа; ниже проверяем пустоту отдельно
            pass
        if not cleaned:
            raise ValueError("Поле не может состоять только из пробелов")
        return cleaned

    @field_validator("query")
    @classmethod
    def validate_query_min_len(cls, value: str) -> str:
        if len(value) < 2:
            raise ValueError("Вопрос слишком короткий (минимум 2 непустых символа)")
        return value


class SourceHit(BaseModel):
    """Один найденный фрагмент (чанк) базы знаний, на который опирается ответ."""

    chunk_id: str = Field(..., description="Уникальный ID чанка, например 'c1'")
    source: str = Field(..., description="Имя файла-источника, например '01_python_dicts_and_matrices.md'")
    section: str = Field(..., description="Заголовок раздела внутри документа")
    rrf_score: float = Field(..., description="Итоговый гибридный балл RRF")
    bm25_score: float = Field(..., description="Лексический балл по точным словам (BM25)")
    cosine_score: float = Field(..., description="Семантический балл по векторам (Cosine)")
    excerpt: str = Field(..., description="Короткая выдержка из найденного чанка")


class TraceStep(BaseModel):
    """Один шаг рассуждения агента в цикле ReAct (чтобы видеть работу «под капотом»)."""

    step: int
    thought: str
    action: str
    observation: str


class AskResponse(BaseModel):
    """Контракт ИСХОДЯЩЕГО JSON-ответа сервиса."""

    answer: str = Field(..., description="Готовый ответ агента со ссылками [c1], [c2]")
    sources: list[SourceHit] = Field(default_factory=list, description="Найденные чанки-источники")
    trace: list[TraceStep] = Field(default_factory=list, description="Журнал шагов ReAct-агента")
    grounded: bool = Field(..., description="True, если ответ подтверждён источниками из базы знаний")
    cached: bool = Field(default=False, description="True, если ответ мгновенно отдан из LRU-кэша")
    tokens_in: int = Field(default=0, description="Сколько входных токенов ушло в промпт")
    tokens_out: int = Field(default=0, description="Сколько выходных токенов сгенерировано")
    cost_usd: str = Field(
        default="0.000000",
        description="Точная стоимость запроса в USD (строка из Decimal, без погрешностей float!)",
    )
    latency_ms: float = Field(default=0.0, description="Время обработки запроса в миллисекундах")


class HealthResponse(BaseModel):
    """Ответ эндпоинта GET /health для Docker и систем мониторинга."""

    status: Literal["ok"]
    chunks_indexed: int
    llm_mode: str
    cache_entries: int
