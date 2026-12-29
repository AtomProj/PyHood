"""PyHood Textbook package — 5 parts, 20 comprehensive chapters."""

from __future__ import annotations

from typing import Any

from .enrichments import apply_enrichments
from .final_extras import apply_final_extras
from .handbook import build_handbook
from .master_insights import apply_master_insights
from .part1_foundations import PART_1
from .part2_collections import PART_2
from .part3_functions_oop import PART_3
from .part4_engineering import PART_4
from .part5_rag_agents import PART_5
from .plain_language import apply_plain_language
from .schema import verify_textbook


def build_textbook(course_data: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    parts = [PART_1, PART_2, PART_3, PART_4, PART_5]
    apply_enrichments(parts)
    apply_final_extras(parts)
    apply_plain_language(parts)
    apply_master_insights(parts)
    handbook = build_handbook(parts)
    raw_book: dict[str, Any] = {
        "schemaVersion": 1,
        "title": "Учебник Python: от модели памяти до ИИ-агентов и RAG",
        "subtitle": (
            "Последовательное руководство в 5 частях и 20 главах по материалам "
            "«Поколения Python», книги А. М. Адонина (2025), современного стека 2026 и my_rag_service."
        ),
        "version": "5.0.0",
        "parts": parts,
        "handbook": handbook,
    }
    return verify_textbook(raw_book, course_data)
