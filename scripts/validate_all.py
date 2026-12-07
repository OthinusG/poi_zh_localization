#!/usr/bin/env python3
"""Validate all M2 translations in PS2-Missing-Translations.json and run negative self-tests."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "PS2-Missing-Translations.json"
LEADING_FORBIDDEN = set("，。、！？：；」』）】…—")


def validate_zh_text(entry_id: int, zh: str, cap: int) -> list[str]:
    errs = []
    if not isinstance(zh, str) or not zh.strip():
        return [f"id {entry_id}: empty or non-string zh"]
    if "\n" in zh or "\r" in zh:
        errs.append(f"id {entry_id}: raw newline in zh")
    if any(ord(c) < 0x20 for c in zh):
        errs.append(f"id {entry_id}: unencodable control char in zh")
    try:
        b_len = len(zh.encode("gbk"))
    except UnicodeEncodeError as e:
        return [f"id {entry_id}: gbk encode error: {e}"]
    if b_len > cap:
        errs.append(f"id {entry_id}: {b_len} bytes > capacity {cap}")
    lines = zh.split("#")
    if len(lines) > 3:
        errs.append(f"id {entry_id}: {len(lines)} lines (>3)")
    for idx, line in enumerate(lines, 1):
        if len(line) > 20:
            errs.append(f"id {entry_id}: line {idx} has {len(line)} chars (>20)")
        if idx > 1 and line and line[0] in LEADING_FORBIDDEN:
            errs.append(f"id {entry_id}: line {idx} starts with closing punct {line[0]!r}")
    return errs


def validate_dataset(data: dict) -> list[str]:
    errs = []
    entries = data.get("entries", [])
    dups = data.get("duplicates", [])
    by_id = {}
    for e in entries:
        eid = e.get("id")
        if eid in by_id:
            errs.append(f"duplicate entry id: {eid}")
        by_id[eid] = e

    dup_min_cap = {}
    for d in dups:
        ref = d.get("reuse_from")
        if ref not in by_id:
            errs.append(f"broken duplicate reference: id {d.get('id')} -> reuse_from {ref}")
            continue
        cap = d.get("capacity_bytes", 10**9)
        if ref not in dup_min_cap or cap < dup_min_cap[ref]:
            dup_min_cap[ref] = cap

    for e in entries:
        eid = e["id"]
        cap = min(e.get("capacity_bytes", 10**9), dup_min_cap.get(eid, 10**9))
        errs.extend(validate_zh_text(eid, e.get("zh", ""), cap))
    return errs


def run_self_tests() -> None:
    # 1. Wrong ID / missing reuse_from
    errs = validate_dataset({
        "entries": [{"id": 1, "capacity_bytes": 20, "zh": "正常文本"}],
        "duplicates": [{"id": 2, "reuse_from": 999, "capacity_bytes": 20}],
    })
    assert any("broken duplicate reference" in e for e in errs), errs

    # 2. Over capacity
    errs = validate_zh_text(10, "一二三四五", 6)
    assert any("bytes > capacity" in e for e in errs), errs

    # 3. Over width (>20 chars)
    errs = validate_zh_text(11, "一" * 21, 100)
    assert any("chars (>20)" in e for e in errs), errs

    # 4. Unencodable / control char
    errs = validate_zh_text(12, "abc\x00def", 100)
    assert any("unencodable control char" in e for e in errs), errs

    print("Self-tests passed (4/4 negative cases caught).")


def main() -> int:
    if "--self-test" in sys.argv:
        run_self_tests()
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    errs = validate_dataset(data)
    if errs:
        print(f"Validation failed ({len(errs)} errors):")
        for err in errs[:20]:
            print(" ", err)
        return 1
    print(
        f"Full dataset validation passed: {len(data['entries'])} entries, "
        f"{len(data['duplicates'])} duplicates."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
