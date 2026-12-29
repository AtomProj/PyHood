import datetime
import json
import pathlib
import re
import sys

SRC_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
sys.path.insert(0, str(SRC_DIR))

from common import verify_course
import ch1_matrices
import ch2_collections
import ch3_dicts
import ch4_std_funcs_oop
import ch5_practice_ai_rag
import ch6_beginner_theory
import ch6_capstone_service
import ch7_adonin_book
from textbook import build_textbook


def main():
    base_data = json.loads((SRC_DIR / "base_43_44.json").read_text(encoding="utf-8"))
    modules = list(base_data["modules"])
    modules.extend(ch1_matrices.get_modules())
    modules.extend(ch2_collections.get_modules())
    modules.extend(ch3_dicts.get_modules())
    modules.extend(ch4_std_funcs_oop.get_modules())
    modules.extend(ch5_practice_ai_rag.get_modules())
    modules.extend(ch6_capstone_service.get_modules())
    modules.extend(ch7_adonin_book.get_modules())
    ch6_beginner_theory.apply(modules)

    course = {
        "schemaVersion": 1,
        "courseTitle": base_data["courseTitle"],
        "modules": modules,
    }

    stats = verify_course(course)
    raw_json = json.dumps(course, ensure_ascii=False, indent=2)

    lessons_path = ROOT_DIR / "lessons.json"
    lessons_path.write_text(raw_json + "\n", encoding="utf-8")

    textbook_data, tb_stats = build_textbook(course)
    raw_tb_json = json.dumps(textbook_data, ensure_ascii=False, indent=2)
    textbook_path = ROOT_DIR / "textbook.json"
    textbook_path.write_text(raw_tb_json + "\n", encoding="utf-8")

    manifest = {
        "schemaVersion": 1,
        "version": "5.0.0",
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": "AtomProj/PyHood",
        "lessonsUrl": "https://raw.githubusercontent.com/AtomProj/PyHood/main/lessons.json",
        "textbookUrl": "https://raw.githubusercontent.com/AtomProj/PyHood/main/textbook.json",
        "modules": stats["modules"],
        "lessons": stats["lessons"],
        "steps": stats["steps"],
        "traps": stats["traps"],
        "textbookParts": tb_stats["parts"],
        "textbookChapters": tb_stats["chapters"],
        "textbookSections": tb_stats["sections"],
        "textbookDefinitions": tb_stats["definitions"],
        "textbookExamples": tb_stats["examples"],
        "textbookCallouts": tb_stats["callouts"],
        "handbookTerms": tb_stats["handbook"],
    }
    manifest_path = ROOT_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    html_path = ROOT_DIR / "index.html"
    html = html_path.read_text(encoding="utf-8")
    assert "</script>" not in raw_json.lower(), "Unsafe </script> in lessons JSON!"
    assert "</script>" not in raw_tb_json.lower(), "Unsafe </script> in textbook JSON!"

    new_html, count = re.subn(
        r'(<script id="default-lessons" type="application/json">\s*)([\s\S]*?)(\s*</script>)',
        lambda m: m.group(1) + raw_json + m.group(3),
        html,
        count=1,
    )
    assert count == 1, "Could not locate #default-lessons in index.html"

    new_html, tb_count = re.subn(
        r'(<script id="default-textbook" type="application/json">\s*)([\s\S]*?)(\s*</script>)',
        lambda m: m.group(1) + raw_tb_json + m.group(3),
        new_html,
        count=1,
    )
    assert tb_count == 1, "Could not locate #default-textbook in index.html"

    html_path.write_text(new_html, encoding="utf-8")

    print(
        f"COURSE VERIFIED: {stats['modules']} modules, "
        f"{stats['lessons']} lessons, {stats['steps']} steps, "
        f"{stats['traps']} traps"
    )
    print(
        f"TEXTBOOK VERIFIED: {tb_stats['parts']} parts, "
        f"{tb_stats['chapters']} chapters, {tb_stats['sections']} sections, "
        f"{tb_stats['definitions']} defs, {tb_stats['examples']} examples "
        f"({tb_stats['runnableExamples']} runnable verified), {tb_stats['callouts']} callouts, "
        f"{tb_stats['tables']} tables, {tb_stats['diagrams']} diagrams, "
        f"{tb_stats['selfChecks']} Q&As, {tb_stats['handbook']} handbook terms"
    )
    print(
        f"lessons.json: {lessons_path.stat().st_size // 1024} KB | "
        f"textbook.json: {textbook_path.stat().st_size // 1024} KB | "
        f"manifest.json: OK | index.html: {html_path.stat().st_size // 1024} KB"
    )


if __name__ == "__main__":
    main()
