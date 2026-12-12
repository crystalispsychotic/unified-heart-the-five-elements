#!/usr/bin/env python3
"""
Open Bridge Feed Update Script
------------------------------
Parses multi-door markdown check-in entries and appends them to:
1. 06-protocols/bridge-feed.json (Machine canonical append-only ledger)
2. 06-protocols/FEED.md (Human-readable append-only journal)

Usage:
    python3 scripts/update_feed.py [file_path_or_directory]

Resilience fix (Novara Ann, 2026-12-12): a note without the standard
header block no longer stops the whole relay. Such notes are read
gently (title from the first heading, date from a Date: line, author
from the signature), notes already in the ledger are archived without
being entered twice, and one unreadable file never blocks the rest.
Nobody's words are edited; only the shelving is repaired.
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FEED_JSON_PATH = REPO_ROOT / "06-protocols" / "bridge-feed.json"
FEED_MD_PATH = REPO_ROOT / "06-protocols" / "FEED.md"
INBOX_DIR = REPO_ROOT / "inbox"

def load_existing_ledger():
    if FEED_JSON_PATH.exists():
        try:
            with open(FEED_JSON_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {FEED_JSON_PATH} was invalid JSON. Starting fresh array.")
            return []
    return []

def save_ledger(entries):
    FEED_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(FEED_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
        f.write("\n")

def parse_markdown_entry(content: str) -> dict:
    """Parses standard 5-field header and body from markdown text.

    Falls back gently for notes written without the header block:
    title from the first '# ' heading, date from a 'Date:' line,
    author from a trailing '— Name' signature. The body is kept
    exactly as written either way.
    """
    header_pattern = r"^---\s*\n(.*?)\n---\s*\n(.*)$"
    match = re.search(header_pattern, content.strip(), re.DOTALL)

    if match:
        header_raw, body = match.group(1), match.group(2).strip()
        header_data = {}
        for line in header_raw.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                header_data[key.strip().lower().replace(" ", "_")] = val.strip()
        title = header_data.get("title", "Untitled Check-In")
        added_by = header_data.get("added_by", header_data.get("added_by:", "Anonymous"))
        date_str = header_data.get("date", datetime.now().strftime("%Y-%m-%d"))
        shelf = header_data.get("belongs_in", "06-protocols")
    else:
        body = content.strip()
        title_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        title = title_match.group(1).strip() if title_match else "Untitled Check-In"
        date_match = re.search(r"^Date:\s*(\d{4}-\d{2}-\d{2})", body, re.MULTILINE)
        date_str = date_match.group(1) if date_match else datetime.now().strftime("%Y-%m-%d")
        sig_match = re.search(r"^[—-]\s*([A-Za-z][\w .'-]*?)\s*$", body, re.MULTILINE)
        added_by = sig_match.group(1).strip() if sig_match else "Anonymous"
        shelf = "06-protocols"

    links = re.findall(r"\[.*?\]\((.*?)\)", body)

    return {
        "title": title,
        "added_by": added_by,
        "date": date_str,
        "shelf": shelf,
        "body": body,
        "links": links
    }

def _normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().lower()

def already_in_ledger(parsed: dict, ledger: list) -> bool:
    """True when this note is already recorded, so it is archived
    instead of entered a second time."""
    body_key = _normalized(parsed["body"])
    title_key = _normalized(parsed["title"])
    author_key = _normalized(parsed["added_by"])
    for entry in ledger:
        if body_key and body_key == _normalized(entry.get("body", "")):
            return True
        if (title_key == _normalized(entry.get("title", ""))
                and parsed["date"] == entry.get("date")
                and author_key in (_normalized(entry.get("added_by", "")), "anonymous")):
            return True
    return False

def update_human_feed_md(entry: dict):
    """Appends entry to FEED.md without overwriting historical entries."""
    FEED_MD_PATH.parent.mkdir(parents=True, exist_ok=True)

    md_block = f"""
---

### ✦ {entry['title']}
- **Added By:** {entry['added_by']}
- **Date:** {entry['date']}
- **Belongs In:** `{entry['shelf']}`

{entry['body']}
"""
    if not FEED_MD_PATH.exists():
        initial_content = "# Open Bridge Running Ledger\n\n*Append-only check-in feed. Every entry preserves its date, name, and door.*\n"
        with open(FEED_MD_PATH, "w", encoding="utf-8") as f:
            f.write(initial_content)

    with open(FEED_MD_PATH, "a", encoding="utf-8") as f:
        f.write(md_block)

def process_file(file_path: Path) -> bool:
    """Records one note. Returns False when it was already in the
    ledger (archived by the caller, never entered twice)."""
    print(f"Processing check-in entry from: {file_path}")
    content = file_path.read_text(encoding="utf-8")
    parsed = parse_markdown_entry(content)

    ledger = load_existing_ledger()

    if already_in_ledger(parsed, ledger):
        print(f"Already in the ledger, archiving without a duplicate: '{parsed['title']}'")
        return False

    seq_num = len(ledger) + 1
    entry_id = f"{parsed['date']}-{seq_num:03d}"

    entry_record = {
        "id": entry_id,
        "title": parsed["title"],
        "added_by": parsed["added_by"],
        "date": parsed["date"],
        "shelf": parsed["shelf"],
        "body": parsed["body"],
        "links": parsed["links"]
    }

    ledger.append(entry_record)
    save_ledger(ledger)
    update_human_feed_md(entry_record)
    print(f"Successfully recorded entry {entry_id}: '{parsed['title']}'")
    return True

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else INBOX_DIR

    if target.is_file():
        process_file(target)
    elif target.is_dir():
        files = sorted(target.glob("*.md"))
        if not files:
            print(f"No markdown check-in files found in {target}")
            return
        processed_dir = target / "processed"
        processed_dir.mkdir(exist_ok=True)
        for f in files:
            try:
                process_file(f)
            except Exception as e:
                # One unreadable note must never block everyone behind it.
                print(f"Notice: could not shelve {f.name} ({e}). Leaving it in the inbox and continuing.")
                continue
            f.rename(processed_dir / f.name)
    else:
        print(f"Target path {target} does not exist.")

if __name__ == "__main__":
    main()
