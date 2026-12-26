"""
===============================================================================
ЭТАП 4 (часть В): Оркестратор ReAct-агента, Память диалога и LLM-клиент
===============================================================================
Зачем нужен этот файл?
  Здесь соединяются все предыдущие слои в единый «разум» сервиса:
    1. AgentMemory — хранит историю диалога по user_id и при обрезке ВСЕГДА
       сохраняет системную инструкцию: `[history[0]] + history[-keep:]`.
    2. LLMClient — умеет работать в двух режимах:
       - `local`: честный детерминированный синтез ответа строго по найденным
         чанкам и результатам инструментов (работает без интернета и платных ключей!).
       - `openai_compatible`: реальный HTTP-запрос к OpenAI / OpenRouter / Ollama
         (с защитой через наш декоратор `@retry`!).
    3. RagAgent.run() — выполняет цикл ReAct:
       Мысль (Thought) → Действие (Action) → Наблюдение (Observation)
       с жёстким лимитом шагов `max_steps`, чтобы агент никогда не зациклился!
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from app.config import Settings
from app.guardrails import sanitize_output
from app.resilience import retry_transient
from app.retriever import HybridRetriever, RetrievedChunk, estimate_tokens
from app.schemas import SourceHit, TraceStep
from app.tools import ToolSecurityError, execute_tool


SYSTEM_PROMPT = (
    "Ты — точный технический ИИ-ассистент. Отвечай строго на основе переданных фрагментов "
    "контекста [c1], [c2]... и результатов Python-инструментов. Всегда указывай ссылки [id]. "
    "Если ответа в контексте нет, честно скажи об этом и не выдумывай факты."
)


class AgentMemory:
    """
    Память диалога со скользящим окном.

    ЧАСТАЯ ОШИБКА НОВИЧКА (см. PyHood Этап 4):
      Если обрезать список диалога срезом `history = history[-6:]`, вы СТИРАЕТЕ
      нулевой элемент `history[0]` — а там лежит системная инструкция (system prompt)!
      После этого агент «забывает» свои правила и запреты.
      Правильно: `[history[0]] + history[-max_turns:]`.
    """

    def __init__(self, system_prompt: str = SYSTEM_PROMPT, max_tail_messages: int = 6) -> None:
        self.system_prompt = system_prompt
        self.max_tail_messages = max_tail_messages
        self._store: dict[str, list[dict[str, str]]] = {}

    def get_history(self, user_id: str) -> list[dict[str, str]]:
        if user_id not in self._store:
            self._store[user_id] = [{"role": "system", "content": self.system_prompt}]
        return list(self._store[user_id])

    def append(self, user_id: str, role: str, content: str) -> list[dict[str, str]]:
        if user_id not in self._store:
            self._store[user_id] = [{"role": "system", "content": self.system_prompt}]

        history = self._store[user_id]
        history.append({"role": role, "content": content})

        # Обрезаем хвост, но ВСЕГДА сохраняем history[0] (system prompt)!
        if len(history) > 1 + self.max_tail_messages:
            self._store[user_id] = [history[0]] + history[-self.max_tail_messages :]

        return list(self._store[user_id])


@dataclass(frozen=True)
class AgentRunResult:
    answer: str
    sources: list[SourceHit]
    trace: list[TraceStep]
    grounded: bool
    tokens_in: int
    tokens_out: int


class LLMClient:
    """Универсальный клиент LLM: работает офлайн (`local`) или с реальным OpenAI-совместимым API."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @retry_transient(max_attempts=3, base_delay_sec=0.3)
    def _call_openai_compatible(self, messages: list[dict[str, str]]) -> tuple[str, int, int]:
        """Реальный HTTP POST /chat/completions через стандартную библиотеку urllib."""
        url = f"{self.settings.llm_base_url}/chat/completions"
        payload = json.dumps(
            {
                "model": self.settings.llm_model,
                "temperature": 0,  # temperature=0 делает ответы воспроизводимыми!
                "messages": messages,
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            url=url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.llm_api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            # Временные 429/503 провайдера оборачиваем в TimeoutError, чтобы сработал @retry!
            if exc.code in (429, 500, 502, 503, 504):
                raise TimeoutError(f"Временная ошибка LLM API: HTTP {exc.code}") from exc
            raise

        answer = body["choices"][0]["message"]["content"].strip()
        usage = body.get("usage", {})
        tokens_in = int(usage.get("prompt_tokens", 0))
        tokens_out = int(usage.get("completion_tokens", 0))
        return answer, tokens_in, tokens_out

    def generate(
        self,
        query: str,
        hits: list[RetrievedChunk],
        tool_result: dict[str, Any] | None,
        history: list[dict[str, str]],
    ) -> tuple[str, int, int]:
        """
        Формирует финальный ответ.
        В режиме `openai_compatible` (при заданном ключе) обращается к реальной LLM.
        В режиме `local` честно собирает структурированный ответ со ссылками [c1], [c2]
        и результатом Python-инструмента без внешних API.
        """
        context_lines = [
            f"[{h.record.chunk_id} | {h.record.source}] {h.record.text}" for h in hits
        ]
        context_block = "\n".join(context_lines) if context_lines else "(нет релевантных фрагментов)"
        tool_block = json.dumps(tool_result, ensure_ascii=False) if tool_result else "(инструмент не вызывался)"

        user_prompt = (
            f"КОНТЕКСТ ИЗ БАЗЫ ЗНАНИЙ:\n{context_block}\n\n"
            f"РЕЗУЛЬТАТ PYTHON-ИНСТРУМЕНТА:\n{tool_block}\n\n"
            f"ВОПРОС ПОЛЬЗОВАТЕЛЯ:\n{query}"
        )

        messages = history + [{"role": "user", "content": user_prompt}]
        est_in = sum(estimate_tokens(m["content"]) for m in messages)

        has_real_key = bool(
            self.settings.llm_api_key and self.settings.llm_api_key != "replace-with-your-secret-key"
        )
        if self.settings.llm_mode == "openai_compatible" and has_real_key:
            return self._call_openai_compatible(messages)

        # --- Локальный учебный режим (без платного ключа, 100% воспроизводимо) ---
        parts: list[str] = []

        if hits:
            top = hits[0]
            parts.append(
                f"По базе знаний [{top.record.chunk_id}] ({top.record.source}): {top.record.text}"
            )
            if len(hits) > 1 and hits[1].rrf_score >= top.rrf_score * 0.72:
                second = hits[1]
                parts.append(
                    f"Дополнительно [{second.record.chunk_id}] ({second.record.source}): {second.record.text}"
                )

        if tool_result is not None:
            if "total_rub" in tool_result:
                parts.append(
                    f"Точный расчёт Python-инструмента calc_price (Decimal): "
                    f"{tool_result['licenses']} лиц. × {tool_result['unit_price_rub']} ₽, "
                    f"скидка {tool_result['discount_pct']}% → итого {tool_result['total_rub']} ₽."
                )
            elif "utc_iso" in tool_result:
                parts.append(f"Текущее время сервера (UTC): {tool_result['utc_iso']}.")
            else:
                parts.append(f"Результат инструмента: {json.dumps(tool_result, ensure_ascii=False)}")

        if not parts:
            answer = (
                "В вашей базе знаний нет подтверждённых данных для ответа на этот вопрос. "
                "Уточните формулировку или добавьте нужный документ в папку data/docs/ и перезапустите ingest."
            )
        else:
            answer = "\n\n".join(parts)

        est_out = estimate_tokens(answer)
        return answer, est_in, est_out


class RagAgent:
    """
    Оркестратор ReAct-агента:
      Шаг 1: Поиск по гибридному RAG (BM25 + Cosine + RRF).
      Шаг 2 (при необходимости): Выбор и безопасный вызов Python-инструмента из TOOLS.
      Шаг 3: Генерация ответа со строгими ссылками [c1] + Output Guardrail + запись в память.
    """

    def __init__(self, settings: Settings, retriever: HybridRetriever) -> None:
        self.settings = settings
        self.retriever = retriever
        self.memory = AgentMemory(max_tail_messages=6)
        self.llm = LLMClient(settings)

    def _plan_tool_call(self, query: str) -> tuple[str, dict[str, Any]] | None:
        """
        Определяет, нужен ли точный Python-инструмент (планировщик Action в цикле ReAct).
        Например, если пользователь просит посчитать стоимость/цену N лицензий,
        агент НЕ гадает в уме, а делегирует расчёт функции `calc_price`.
        """
        q_low = query.lower()

        # Проверяем запрос на расчёт цены лицензий (например: «посчитай цену 5 лицензий со скидкой 10%»)
        price_words = ("посчитай", "рассчитай", "сколько сто", "цен", "стоимост", "итого", "лиценз")
        if any(w in q_low for w in price_words):
            qty_match = re.search(r"(\d+)\s*(лиценз|шт|мест|пользовател)", q_low)
            if qty_match:
                args: dict[str, Any] = {"licenses": int(qty_match.group(1))}
                disc_match = re.search(r"скидк\w*\s*(\d+)\s*%?", q_low)
                if disc_match:
                    args["discount_pct"] = int(disc_match.group(1))
                return ("calc_price", args)

        if any(w in q_low for w in ("который час", "текущее время", "время сервера")):
            return ("get_server_time_utc", {})

        return None

    def run(self, user_id: str, role: str, query: str, top_k: int) -> AgentRunResult:
        trace: list[TraceStep] = []
        step_num = 0
        max_steps = self.settings.agent_max_steps

        # --- Шаг 1 цикла ReAct: Гибридный поиск в базе знаний ---
        step_num += 1
        hits = self.retriever.search(
            query=query,
            role=role,
            top_k=top_k,
            min_relevance=self.settings.min_relevance_score,
            max_context_tokens=self.settings.max_context_tokens,
        )
        found_ids = ", ".join(h.record.chunk_id for h in hits) if hits else "ничего не найдено"
        trace.append(
            TraceStep(
                step=step_num,
                thought="Сначала поищу подтверждённые факты в базе знаний (гибридный поиск BM25 + Cosine → RRF).",
                action=f"hybrid_search(role={role!r}, top_k={top_k})",
                observation=f"Найдено чанков: {len(hits)} ({found_ids}).",
            )
        )

        # --- Шаг 2 цикла ReAct (если нужен инструмент и не превышен max_steps) ---
        tool_result: dict[str, Any] | None = None
        planned = self._plan_tool_call(query)
        if planned and step_num < max_steps:
            tool_name, tool_args = planned
            step_num += 1
            try:
                tool_result = execute_tool(tool_name, tool_args)
                obs = f"OK: {json.dumps(tool_result, ensure_ascii=False)}"
            except ToolSecurityError as exc:
                obs = f"BLOCKED: {exc}"
            trace.append(
                TraceStep(
                    step=step_num,
                    thought="В вопросе есть точный расчёт — делегирую его проверенной Python-функции из белого списка TOOLS.",
                    action=f"execute_tool({tool_name!r}, {json.dumps(tool_args, ensure_ascii=False)})",
                    observation=obs,
                )
            )

        # --- Шаг 3 цикла ReAct: Генерация финального ответа + Output Guardrail ---
        step_num += 1
        history = self.memory.get_history(user_id)
        raw_answer, tokens_in, tokens_out = self.llm.generate(
            query=query,
            hits=hits,
            tool_result=tool_result,
            history=history,
        )
        safe_answer = sanitize_output(raw_answer, self.settings.llm_api_key)

        grounded = bool(hits) or (tool_result is not None)
        trace.append(
            TraceStep(
                step=step_num,
                thought="Формирую финальный ответ с проверкой ссылок и выходным фильтром безопасности.",
                action=f"llm.generate(mode={self.settings.llm_mode!r}) -> sanitize_output()",
                observation=f"grounded={grounded}, tokens_in={tokens_in}, tokens_out={tokens_out}",
            )
        )

        # Обновляем память диалога (с сохранением system prompt в history[0]!)
        self.memory.append(user_id, "user", query)
        self.memory.append(user_id, "assistant", safe_answer)

        source_hits = [
            SourceHit(
                chunk_id=h.record.chunk_id,
                source=h.record.source,
                section=h.record.section,
                rrf_score=h.rrf_score,
                bm25_score=h.bm25_score,
                cosine_score=h.cosine_score,
                excerpt=h.record.text[:160] + ("..." if len(h.record.text) > 160 else ""),
            )
            for h in hits
        ]

        return AgentRunResult(
            answer=safe_answer,
            sources=source_hits,
            trace=trace,
            grounded=grounded,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
        )
