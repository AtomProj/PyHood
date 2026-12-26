"""
Пакет app — ядро учебного ИИ-сервиса my_rag_service (RAG + ReAct-агент + FastAPI).
Каждый модуль соответствует одному этапу архитектуры из PyHood v2.8.0:
  Этап 1: config.py, schemas.py   — Контракт данных, валидация, 12-Factor .env
  Этап 2: ingest.py               — Чанкинг с overlap, метаданные, SQLite
  Этап 3: retriever.py            — Гибридный поиск (BM25 + Cosine + RRF + i < j)
  Этап 4: guardrails.py, tools.py, agent.py — Безопасность, TOOLS/SCHEMA, ReAct + Память
  Этап 5: resilience.py, api.py   — LRU-кэш, Rate Limit (429), @retry, FastAPI + SSE yield
"""
