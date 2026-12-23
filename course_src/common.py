import contextlib
import io
import json


def v_val(name, value, changed=False):
    obj = {"name": name, "value": str(value)}
    if changed:
        obj["changed"] = True
    return obj


def v_idx(name, value, changed=False):
    obj = {"name": name, "value": str(value), "kind": "index"}
    if changed:
        obj["changed"] = True
    return obj


def v_ref(name, ref_id, changed=False):
    obj = {"name": name, "ref": ref_id}
    if changed:
        obj["changed"] = True
    return obj


def h_list(hid, label, items, changed=False, changed_idx=None, active_idx=None):
    obj = {"id": hid, "type": "list", "label": label, "items": items}
    if changed:
        obj["changed"] = True
    if changed_idx is not None:
        obj["changedIndices"] = list(changed_idx)
    if active_idx is not None:
        obj["activeIndex"] = active_idx
    return obj


def h_tuple(hid, label, items, changed=False, active_idx=None):
    obj = {"id": hid, "type": "tuple", "label": label, "items": items}
    if changed:
        obj["changed"] = True
    if active_idx is not None:
        obj["activeIndex"] = active_idx
    return obj


def h_dict(hid, label, entries, changed=False, changed_keys=None):
    """entries: dict or list of (key_str, value_or_ref_dict)."""
    norm = []
    if isinstance(entries, dict):
        for k, v in entries.items():
            norm.append({"key": repr(k), "value": v})
    else:
        for k, v in entries:
            if isinstance(v, dict) and "ref" in v and len(v) == 1:
                norm.append({"key": k, "ref": v["ref"]})
            else:
                norm.append({"key": k, "value": v})
    obj = {"id": hid, "type": "dict", "label": label, "entries": norm}
    if changed:
        obj["changed"] = True
    if changed_keys is not None:
        obj["changedKeys"] = list(changed_keys)
    return obj


def h_set(hid, label, items, changed=False):
    obj = {"id": hid, "type": "set", "label": label, "items": list(items)}
    if changed:
        obj["changed"] = True
    return obj


def h_obj(hid, class_name, label, attrs, changed=False, changed_keys=None):
    """attrs: list of (attr_name, value_or_ref_dict)."""
    norm = []
    for k, v in attrs:
        if isinstance(v, dict) and "ref" in v and len(v) == 1:
            norm.append({"key": k, "ref": v["ref"]})
        else:
            norm.append({"key": k, "value": v})
    obj = {"id": hid, "type": "object", "className": class_name, "label": label, "attrs": norm}
    if changed:
        obj["changed"] = True
    if changed_keys is not None:
        obj["changedKeys"] = list(changed_keys)
    return obj


def verify_course(data):
    seen_mods = set()
    seen_lessons = set()
    total_lessons = 0
    total_steps = 0
    total_traps = 0

    for mod in data["modules"]:
        mid = mod["id"]
        assert mid not in seen_mods, f"Duplicate module id: {mid}"
        seen_mods.add(mid)
        assert mod.get("title") and mod.get("lessons"), f"Module {mid} missing title/lessons"

        for lesson in mod["lessons"]:
            lid = lesson["id"]
            assert lid not in seen_lessons, f"Duplicate lesson id: {lid}"
            seen_lessons.add(lid)
            total_lessons += 1

            for req in ("title", "subtitle", "theory", "debugger", "traps"):
                assert req in lesson and lesson[req], f"{lid}: missing {req}"
            assert lesson["theory"].get("keyIdea"), f"{lid}: missing keyIdea"
            assert lesson["theory"].get("sections"), f"{lid}: missing sections"
            assert len(lesson["traps"]) >= 2, f"{lid}: expected >= 2 traps"

            dbg = lesson["debugger"]
            code_lines = dbg["code"]
            steps = dbg["steps"]
            assert code_lines and steps, f"{lid}: empty code/steps"

            for si, st in enumerate(steps):
                total_steps += 1
                assert 1 <= st["line"] <= len(code_lines), (
                    f"{lid} step {si + 1}: line {st['line']} out of range 1..{len(code_lines)}"
                )
                assert st.get("explanation"), f"{lid} step {si + 1}: empty explanation"
                heap_ids = {h["id"] for h in st.get("heap", [])}
                for v in st.get("vars", []):
                    if "ref" in v:
                        assert v["ref"] in heap_ids, f"{lid} step {si + 1}: dangling var ref {v['ref']}"
                for h in st.get("heap", []):
                    for it in h.get("items", []):
                        if isinstance(it, dict) and "ref" in it:
                            assert it["ref"] in heap_ids, f"{lid} step {si + 1}: dangling item ref {it['ref']}"
                    for en in h.get("entries", []):
                        if "ref" in en:
                            assert en["ref"] in heap_ids, f"{lid} step {si + 1}: dangling entry ref {en['ref']}"
                        if isinstance(en.get("value"), dict) and "ref" in en["value"]:
                            assert en["value"]["ref"] in heap_ids, f"{lid} step {si + 1}: dangling dict value ref"
                    for at in h.get("attrs", []):
                        if "ref" in at:
                            assert at["ref"] in heap_ids, f"{lid} step {si + 1}: dangling attr ref {at['ref']}"

            # Execute debugger code and check final stdout
            buf = io.StringIO()
            ns = {}
            with contextlib.redirect_stdout(buf):
                exec("\n".join(code_lines), ns)
            got_lines = buf.getvalue().splitlines()
            exp_lines = steps[-1].get("stdout", [])
            assert got_lines == exp_lines, (
                f"[{mid}] {lid} stdout mismatch:\n  got: {got_lines!r}\n  exp: {exp_lines!r}"
            )

            # Execute traps
            for trap in lesson["traps"]:
                total_traps += 1
                tbuf = io.StringIO()
                exc_line = None
                try:
                    with contextlib.redirect_stdout(tbuf):
                        exec(trap["code"], {})
                except Exception as exc:
                    exc_line = f"{type(exc).__name__}: {exc}"
                cleaned = "\n".join(line.rstrip() for line in tbuf.getvalue().splitlines()).strip()
                if exc_line:
                    got_out = f"{cleaned}\n{exc_line}" if cleaned else exc_line
                else:
                    got_out = "\n".join(line.rstrip() for line in tbuf.getvalue().splitlines())
                assert got_out == trap["output"], (
                    f"[{mid}] {lid}/{trap['id']} trap mismatch:\n  got: {got_out!r}\n  exp: {trap['output']!r}"
                )

    return {
        "modules": len(data["modules"]),
        "lessons": total_lessons,
        "steps": total_steps,
        "traps": total_traps,
    }
