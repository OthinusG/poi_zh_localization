#!/usr/bin/env python3
"""Extract, validate, and apply batch translations for PS2-Missing-Translations.json."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "PS2-Missing-Translations.json"
TMP_DIR = ROOT / "tmp"

CLOSING_PUNCT = set("」』）】〉》〕｝！？。，、；：…—")


def byte_len(text: str) -> int:
    # '#' counts as 1 byte; full-width / CJK chars count as 2 bytes; ASCII as 1 byte.
    total = 0
    for ch in text:
        total += 1 if ord(ch) < 128 else 2
    return total


def validate_zh(entry_id: int, zh: str, max_bytes: int) -> list[str]:
    errors = []
    if not zh:
        errors.append(f"id {entry_id}: empty zh")
        return errors
    if "\n" in zh or "\r" in zh:
        errors.append(f"id {entry_id}: contains raw newline")
    lines = zh.split("#")
    if len(lines) > 3:
        errors.append(f"id {entry_id}: {len(lines)} lines (>3)")
    for idx, line in enumerate(lines):
        if len(line) > 20:
            errors.append(f"id {entry_id}: line {idx+1} has {len(line)} chars (>20): {line}")
        if idx > 0 and line and line[0] in CLOSING_PUNCT:
            errors.append(f"id {entry_id}: line {idx+1} starts with closing punct '{line[0]}'")
    blen = byte_len(zh)
    if blen > max_bytes:
        errors.append(f"id {entry_id}: {blen} bytes > capacity {max_bytes}")
    return errors


def load_data() -> dict:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_extract(batch: str) -> None:
    data = load_data()
    dup_caps: dict[int, list[int]] = {}
    for d in data["duplicates"]:
        dup_caps.setdefault(d["reuse_from"], []).append(d["capacity_bytes"])

    items = []
    for e in data["entries"]:
        if e["batch"] == batch:
            caps = [e["capacity_bytes"]] + dup_caps.get(e["id"], [])
            item = {
                "id": e["id"],
                "file": e["file"],
                "speaker_jp": e["speaker_jp"],
                "jp": e["jp"],
                "max_bytes": min(caps),
            }
            if "reference_zh" in e and e["reference_zh"]:
                item["reference_zh"] = e["reference_zh"]
            items.append(item)

    TMP_DIR.mkdir(exist_ok=True)
    out_path = TMP_DIR / f"{batch}_src.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"Extracted {len(items)} entries for {batch} -> {out_path}")


def cmd_apply(batch: str, zh_file: str) -> None:
    data = load_data()
    with open(zh_file, "r", encoding="utf-8") as f:
        zh_map_raw = json.load(f)
    zh_map = {int(k): v for k, v in zh_map_raw.items()}

    dup_caps: dict[int, list[int]] = {}
    for d in data["duplicates"]:
        dup_caps.setdefault(d["reuse_from"], []).append(d["capacity_bytes"])

    target_ids = [e["id"] for e in data["entries"] if e["batch"] == batch]
    missing = set(target_ids) - set(zh_map.keys())
    extra = set(zh_map.keys()) - set(target_ids)
    if missing or extra:
        print(f"ID mismatch! missing={sorted(missing)[:5]}, extra={sorted(extra)[:5]}", file=sys.stderr)
        sys.exit(1)

    all_errors = []
    for e in data["entries"]:
        if e["batch"] == batch:
            zh = zh_map[e["id"]]
            caps = [e["capacity_bytes"]] + dup_caps.get(e["id"], [])
            all_errors.extend(validate_zh(e["id"], zh, min(caps)))

    if all_errors:
        print(f"Validation failed ({len(all_errors)} errors):", file=sys.stderr)
        for err in all_errors[:30]:
            print(" ", err, file=sys.stderr)
        sys.exit(1)

    for e in data["entries"]:
        if e["batch"] == batch:
            e["zh"] = zh_map[e["id"]]

    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    text_crlf = text.replace("\n", "\r\n")
    with open(JSON_PATH, "wb") as f:
        f.write(text_crlf.encode("utf-8"))
    print(f"Applied {len(target_ids)} translations for {batch} successfully.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: batch_io.py extract <batch> | apply <batch> <zh_json>")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "extract":
        cmd_extract(sys.argv[2])
    elif cmd == "apply":
        cmd_apply(sys.argv[2], sys.argv[3])
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        sys.exit(1)
