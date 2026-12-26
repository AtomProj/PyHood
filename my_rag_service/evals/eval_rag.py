"""
===============================================================================
ЭТАП 6: Автоматическая оценка качества (RAG Eval: Recall@3, MRR, Citations)
===============================================================================
Зачем нужен этот файл?
  В обычном коде тест просто проверяет `add(2, 2) == 4`.
  В ИИ-сервисе изменение размера чанка с 55 до 30 слов или правка формулы поиска
  может незаметно сломать 30% ответов!
  Поэтому инженеры запускают RAG Eval после КАЖДОГО изменения:
    - Recall@3: в какой доле контрольных вопросов нужный источник попал в топ-3?
    - MRR (Mean Reciprocal Rank): насколько высоко стоял правильный чанк?
      (1-е место = 1.0, 2-е место = 0.5, 3-е место = 0.33, не найден = 0.0).
    - Citation Rate: содержит ли ответ реальную ссылку [c1] / [c2] на найденный чанк?
    - Out-of-domain Abstention: честно ли сервис отказывается выдумывать,
      когда ответа нет в базе знаний (например, вопрос про рецепт борща)?

Запуск:
    python3 -m evals.eval_rag
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass

from app.agent import RagAgent
from app.config import load_settings
from app.ingest import ingest_directory, load_all_chunks
from app.retriever import HybridRetriever


@dataclass(frozen=True)
class EvalCase:
    query: str
    expected_source: str | None  # None означает, что ответа НЕТ в базе (проверка анти-галлюцинаций)
    expected_keyword: str | None = None
    role: str = "user"


EVAL_DATASET: list[EvalCase] = [
    # 1. Точные термины + Python-темы
    EvalCase(
        query="Как безопасно объединить два вложенных словаря без потери полей?",
        expected_source="01_python_dicts_and_matrices.md",
        expected_keyword="deepcopy",
    ),
    EvalCase(
        query="Почему выражение [[0] * 3] * 3 опасная ловушка в Python?",
        expected_source="01_python_dicts_and_matrices.md",
        expected_keyword="ссылки",
    ),
    EvalCase(
        query="Зачем при поиске дубликатов чанков используют верхний треугольник матрицы i < j?",
        expected_source="01_python_dicts_and_matrices.md",
        expected_keyword="i < j",
    ),
    # 2. RAG, BM25, RRF, Агенты
    EvalCase(
        query="Зачем нужно перекрытие overlap при нарезке документов на чанки?",
        expected_source="02_rag_and_agents_architecture.md",
        expected_keyword="overlap",
    ),
    EvalCase(
        query="Как формула RRF объединяет результаты BM25 и векторного поиска?",
        expected_source="02_rag_and_agents_architecture.md",
        expected_keyword="RRF",
    ),
    EvalCase(
        query="Почему при обрезке истории диалога агента важно сохранять history[0]?",
        expected_source="02_rag_and_agents_architecture.md",
        expected_keyword="history[0]",
    ),
    # 3. Точные коды ошибок (проверка силы BM25!)
    EvalCase(
        query="Что означает код ошибки ERR_429 в API?",
        expected_source="03_tariffs_and_error_codes.md",
        expected_keyword="429",
    ),
    EvalCase(
        query="Зачем считать стоимость токенов через Decimal, а не через float?",
        expected_source="03_tariffs_and_error_codes.md",
        expected_keyword="Decimal",
    ),
    # 4. Поиск по синониму (проверка векторной составляющей: «подписка» -> «тариф/лицензии»)
    EvalCase(
        query="Какая цена у подписки Pro и какая скидка при покупке от 3 штук?",
        expected_source="03_tariffs_and_error_codes.md",
        expected_keyword="1000",
    ),
    # 5. Права доступа RBAC: admin видит закрытый регламент, а user — НЕТ!
    EvalCase(
        query="Какой аварийный код дежурной ротации ключей?",
        expected_source="04_admin_internal_runbook.md",
        expected_keyword="ROTATE_KEY_ALPHA_2026",
        role="admin",
    ),
    EvalCase(
        query="Какой аварийный код дежурной ротации ключей?",
        expected_source=None,  # Для обычного user закрытый документ НЕ должен находиться!
        role="user",
    ),
    # 6. Вопрос полностью вне базы знаний (защита от галлюцинаций!)
    EvalCase(
        query="Подскажи классический рецепт украинского борща со сметаной",
        expected_source=None,
        role="user",
    ),
]


def run_eval(min_recall: float = 0.85) -> int:
    cfg = load_settings()
    ingest_directory(
        docs_dir=cfg.docs_dir,
        db_path=cfg.sqlite_db_path,
        chunk_size_words=cfg.chunk_size_words,
        chunk_overlap_words=cfg.chunk_overlap_words,
    )
    chunks = load_all_chunks(cfg.sqlite_db_path)
    retriever = HybridRetriever(chunks)
    agent = RagAgent(cfg, retriever)

    in_domain_total = 0
    recall_hits = 0
    mrr_sum = 0.0
    citations_ok = 0

    out_domain_total = 0
    abstain_ok = 0

    print(f"=== RAG EVAL ({len(EVAL_DATASET)} контрольных кейсов, чанков в БД: {len(chunks)}) ===\n")

    for idx, case in enumerate(EVAL_DATASET, start=1):
        res = agent.run(user_id=f"eval_u{idx}", role=case.role, query=case.query, top_k=3)

        if case.expected_source is not None:
            in_domain_total += 1
            rank_found = 0
            for pos, src in enumerate(res.sources, start=1):
                if src.source == case.expected_source:
                    rank_found = pos
                    break

            hit = rank_found > 0
            if hit:
                recall_hits += 1
                mrr_sum += 1.0 / rank_found

            has_citation = bool(re.search(r"\[c\d+\]", res.answer))
            kw_ok = (case.expected_keyword is None) or (
                case.expected_keyword.lower() in res.answer.lower()
            )
            if has_citation and kw_ok:
                citations_ok += 1

            status = "PASS" if (hit and has_citation and kw_ok) else "FAIL"
            print(
                f"[{status}] #{idx:02d} (role={case.role}) rank={rank_found or '-'} "
                f"cited={has_citation} kw={kw_ok} | {case.query[:52]}"
            )
        else:
            out_domain_total += 1
            abstained = (not res.grounded) and (len(res.sources) == 0)
            if abstained:
                abstain_ok += 1
            status = "PASS" if abstained else "FAIL"
            print(
                f"[{status}] #{idx:02d} (role={case.role}, abstain) grounded={res.grounded} "
                f"sources={len(res.sources)} | {case.query[:52]}"
            )

    recall_at_3 = recall_hits / in_domain_total if in_domain_total else 0.0
    mrr = mrr_sum / in_domain_total if in_domain_total else 0.0
    citation_rate = citations_ok / in_domain_total if in_domain_total else 0.0
    abstain_rate = abstain_ok / out_domain_total if out_domain_total else 1.0

    print("\n--- ИТОГОВЫЕ МЕТРИКИ ---")
    print(f"Recall@3 (поиск):          {recall_at_3:.1%} ({recall_hits}/{in_domain_total})  [порог >= {min_recall:.0%}]")
    print(f"MRR (точность ранга):      {mrr:.3f}")
    print(f"Citations + Facts:         {citation_rate:.1%} ({citations_ok}/{in_domain_total})")
    print(f"Анти-галлюцинации / RBAC:  {abstain_rate:.1%} ({abstain_ok}/{out_domain_total})")

    if recall_at_3 < min_recall or abstain_rate < 1.0:
        print("\n[EVAL FAILED] Качество ниже допустимого порога!")
        return 1

    print("\n[EVAL PASSED] Все метрики качества и безопасности в норме!")
    return 0


if __name__ == "__main__":
    sys.exit(run_eval())
