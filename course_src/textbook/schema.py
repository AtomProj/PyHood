"""Schema builders and strict Python 3.12 verifier for the PyHood Textbook."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import traceback
from typing import Any

ALLOWED_CALLOUT_KINDS = {
    "under_hood",
    "analogy",
    "pitfall",
    "deep_dive",
    "rag_bridge",
    "master_tip",
}

ALLOWED_DIAGRAMS = {
    "tb-memory-refs",
    "tb-string-slices",
    "tb-matrix-quarters",
    "tb-dict-hashtable",
    "tb-legb-stack",
    "tb-oop-mro-slots",
    "tb-gil-asyncio",
    "tb-rag-pipeline",
}


def part(
    id: str,
    num: int,
    title: str,
    description: str,
    chapters: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "id": id,
        "num": num,
        "title": title,
        "description": description,
        "chapters": chapters,
    }


def chapter(
    id: str,
    num: int,
    title: str,
    subtitle: str,
    read_minutes: int,
    level: str,
    goals: list[str],
    related_modules: list[str],
    sections: list[dict[str, Any]],
    takeaways: list[str],
    self_check: list[dict[str, str]],
    related_lab: str | None = None,
) -> dict[str, Any]:
    obj: dict[str, Any] = {
        "id": id,
        "num": num,
        "title": title,
        "subtitle": subtitle,
        "readMinutes": read_minutes,
        "level": level,
        "goals": goals,
        "relatedModules": related_modules,
        "sections": sections,
        "takeaways": takeaways,
        "selfCheck": self_check,
    }
    if related_lab:
        obj["relatedLab"] = related_lab
    return obj


def section(
    id: str,
    num: str,
    title: str,
    blocks: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "id": id,
        "num": num,
        "title": title,
        "blocks": blocks,
    }


def prose(paragraphs: list[str], bullets: list[str] | None = None) -> dict[str, Any]:
    blk: dict[str, Any] = {"type": "prose", "paragraphs": paragraphs}
    if bullets:
        blk["bullets"] = bullets
    return blk


def definition(term: str, formal: str, simple: str) -> dict[str, Any]:
    return {
        "type": "definition",
        "term": term,
        "formal": formal,
        "simple": simple,
    }


def example(
    title: str,
    code: str,
    output: str,
    breakdown: list[str],
    conclusion: str,
    intro: str = "",
    runnable: bool = True,
    expect_error: str | None = None,
) -> dict[str, Any]:
    return {
        "type": "example",
        "title": title,
        "intro": intro,
        "code": code.strip("\n"),
        "output": output.strip("\n"),
        "breakdown": breakdown,
        "conclusion": conclusion,
        "_runnable": runnable,
        "_expect_error": expect_error,
    }


def callout(
    kind: str,
    title: str,
    paragraphs: list[str] | None = None,
    bullets: list[str] | None = None,
    code: str | None = None,
    table: dict[str, Any] | None = None,
    default_open: bool = False,
) -> dict[str, Any]:
    if kind not in ALLOWED_CALLOUT_KINDS:
        raise ValueError(f"Unknown callout kind: {kind}")
    blk: dict[str, Any] = {
        "type": "callout",
        "kind": kind,
        "title": title,
        "defaultOpen": default_open,
    }
    if paragraphs:
        blk["paragraphs"] = paragraphs
    if bullets:
        blk["bullets"] = bullets
    if code is not None:
        blk["code"] = code.strip("\n")
    if table is not None:
        blk["table"] = table
    return blk


def table(headers: list[str], rows: list[list[str]], caption: str = "") -> dict[str, Any]:
    blk: dict[str, Any] = {"type": "table", "headers": headers, "rows": rows}
    if caption:
        blk["caption"] = caption
    return blk


def rule(title: str, text: str) -> dict[str, Any]:
    return {"type": "rule", "title": title, "text": text}


def diagram(diagram_id: str, caption: str) -> dict[str, Any]:
    if diagram_id not in ALLOWED_DIAGRAMS:
        raise ValueError(f"Unknown diagram id: {diagram_id}")
    return {"type": "diagram", "diagramId": diagram_id, "caption": caption}


def qa(q: str, a: str) -> dict[str, str]:
    return {"q": q, "a": a}


def _strip_internal(block: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in block.items() if not k.startswith("_")}


def _run_example(ch_id: str, ex: dict[str, Any]) -> None:
    if not ex.get("_runnable", True):
        return
    code = ex["code"]
    expected = ex["output"].strip()
    expect_err = ex.get("_expect_error")
    ns: dict[str, Any] = {"__name__": "__main__"}
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(code, f"<textbook:{ch_id}:{ex['title']}>", "exec"), ns, ns)
    except Exception as exc:
        err_name = type(exc).__name__
        if expect_err:
            if err_name != expect_err:
                raise AssertionError(
                    f"[{ch_id}] '{ex['title']}': expected {expect_err}, got {err_name}: {exc}"
                ) from exc
            if expect_err not in expected:
                raise AssertionError(
                    f"[{ch_id}] '{ex['title']}': expected output must mention {expect_err}, got:\n{expected}"
                )
            return
        raise AssertionError(
            f"[{ch_id}] '{ex['title']}' crashed unexpectedly:\n{traceback.format_exc()}"
        ) from exc

    if expect_err:
        raise AssertionError(
            f"[{ch_id}] '{ex['title']}': expected exception {expect_err}, but code succeeded with stdout:\n{buf.getvalue()}"
        )

    actual = buf.getvalue().strip()
    if actual != expected:
        raise AssertionError(
            f"[{ch_id}] '{ex['title']}' stdout mismatch!\n"
            f"--- EXPECTED ---\n{expected}\n"
            f"--- ACTUAL ---\n{actual}"
        )


def verify_textbook(
    book: dict[str, Any],
    course_data: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    cleaned = copy.deepcopy(book)
    mod_ids = {m["id"] for m in course_data.get("modules", [])}

    parts = cleaned.get("parts", [])
    assert len(parts) == 5, f"Expected 5 parts, got {len(parts)}"

    seen_part_ids: set[str] = set()
    seen_ch_ids: set[str] = set()
    seen_sec_ids: set[str] = set()
    seen_diagrams: set[str] = set()

    ch_nums: list[int] = []
    stats = {
        "parts": len(parts),
        "chapters": 0,
        "sections": 0,
        "definitions": 0,
        "examples": 0,
        "runnableExamples": 0,
        "callouts": 0,
        "tables": 0,
        "diagrams": 0,
        "selfChecks": 0,
    }

    for p_idx, p in enumerate(parts, 1):
        assert p["id"] not in seen_part_ids, f"Duplicate part id: {p['id']}"
        seen_part_ids.add(p["id"])
        assert p["num"] == p_idx, f"Part {p['id']} num={p['num']} expected {p_idx}"

        for ch in p["chapters"]:
            cid = ch["id"]
            assert cid not in seen_ch_ids, f"Duplicate chapter id: {cid}"
            seen_ch_ids.add(cid)
            ch_nums.append(ch["num"])
            stats["chapters"] += 1

            for mid in ch["relatedModules"]:
                assert mid in mod_ids, f"[{cid}] Unknown relatedModule: {mid}"

            assert len(ch["goals"]) >= 3, f"[{cid}] needs >=3 goals"
            assert len(ch["sections"]) >= 4, f"[{cid}] needs >=4 sections"
            assert len(ch["takeaways"]) >= 4, f"[{cid}] needs >=4 takeaways"
            assert len(ch["selfCheck"]) >= 3, f"[{cid}] needs >=3 selfCheck items"
            stats["selfChecks"] += len(ch["selfCheck"])

            ch_defs = 0
            ch_exs = 0
            ch_calls = 0

            for sec in ch["sections"]:
                sid = sec["id"]
                assert sid not in seen_sec_ids, f"Duplicate section id: {sid}"
                seen_sec_ids.add(sid)
                stats["sections"] += 1

                new_blocks: list[dict[str, Any]] = []
                for blk in sec["blocks"]:
                    bt = blk["type"]
                    if bt == "definition":
                        assert blk["term"].strip() and blk["formal"].strip() and blk["simple"].strip()
                        ch_defs += 1
                        stats["definitions"] += 1
                    elif bt == "example":
                        assert blk["code"].strip() and blk["output"].strip(), f"[{cid}] empty code/output in {blk['title']}"
                        assert blk["breakdown"] and blk["conclusion"].strip(), f"[{cid}] missing breakdown/conclusion in {blk['title']}"
                        if blk.get("_runnable", True):
                            stats["runnableExamples"] += 1
                        _run_example(cid, blk)
                        ch_exs += 1
                        stats["examples"] += 1
                    elif bt == "callout":
                        assert blk["kind"] in ALLOWED_CALLOUT_KINDS
                        if "table" in blk and blk["table"]:
                            stats["tables"] += 1
                        ch_calls += 1
                        stats["callouts"] += 1
                    elif bt == "table":
                        assert blk["headers"] and blk["rows"]
                        col_n = len(blk["headers"])
                        for row in blk["rows"]:
                            assert len(row) == col_n, f"[{cid}] table row len mismatch in {blk['headers']}"
                        stats["tables"] += 1
                    elif bt == "diagram":
                        assert blk["diagramId"] in ALLOWED_DIAGRAMS
                        seen_diagrams.add(blk["diagramId"])
                        stats["diagrams"] += 1
                    elif bt in {"prose", "rule"}:
                        pass
                    else:
                        raise ValueError(f"[{cid}] Unknown block type: {bt}")

                    new_blocks.append(_strip_internal(blk))
                sec["blocks"] = new_blocks

            assert ch_defs >= 3, f"[{cid}] needs >=3 definitions, got {ch_defs}"
            assert ch_exs >= 3, f"[{cid}] needs >=3 examples, got {ch_exs}"
            assert ch_calls >= 4, f"[{cid}] needs >=4 callouts, got {ch_calls}"

    assert ch_nums == list(range(1, 21)), f"Chapter nums not 1..20: {ch_nums}"
    assert stats["sections"] >= 85, f"Need >=85 sections, got {stats['sections']}"
    assert stats["definitions"] >= 75, f"Need >=75 definitions, got {stats['definitions']}"
    assert stats["examples"] >= 75, f"Need >=75 examples, got {stats['examples']}"
    assert stats["callouts"] >= 110, f"Need >=110 callouts, got {stats['callouts']}"
    assert stats["tables"] >= 20, f"Need >=20 tables, got {stats['tables']}"
    assert len(seen_diagrams) == 8, f"Need all 8 diagrams, got {sorted(seen_diagrams)}"
    assert stats["selfChecks"] >= 70, f"Need >=70 selfCheck items, got {stats['selfChecks']}"

    handbook = cleaned.get("handbook", [])
    assert isinstance(handbook, list) and len(handbook) >= 100, f"Need >=100 handbook entries, got {len(handbook)}"
    seen_hb_ids: set[str] = set()
    for hb in handbook:
        assert hb["id"] not in seen_hb_ids, f"Duplicate handbook id: {hb['id']}"
        seen_hb_ids.add(hb["id"])
        assert hb["term"].strip() and hb["formal"].strip() and hb["simple"].strip()
        assert hb["chapterId"] in seen_ch_ids, f"Handbook {hb['id']} bad chapterId {hb['chapterId']}"
        assert hb["secId"] in seen_sec_ids, f"Handbook {hb['id']} bad secId {hb['secId']}"
    stats["handbook"] = len(handbook)

    raw_bytes = len(json.dumps(cleaned, ensure_ascii=False).encode("utf-8"))
    stats["sizeKB"] = raw_bytes // 1024
    assert raw_bytes >= 280 * 1024, f"Textbook JSON too small: {raw_bytes} bytes (<280 KB)"

    return cleaned, stats
