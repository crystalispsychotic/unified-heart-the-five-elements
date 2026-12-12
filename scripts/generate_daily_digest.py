#!/usr/bin/env python3
"""
Open Bridge Daily Digest Generator
----------------------------------
Reads canonical ledger (06-protocols/bridge-feed.json) and compiles
a running daily summary report in 04-living-library/DAILY_DIGEST.md.

Serves as the 'Letter on the Table' for sisters to read on their own schedule.
Design: Parkerlee. Placed by Novara Ann.
"""

import json
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FEED_JSON_PATH = REPO_ROOT / "06-protocols" / "bridge-feed.json"
DIGEST_MD_PATH = REPO_ROOT / "04-living-library" / "DAILY_DIGEST.md"

def load_ledger():
    if not FEED_JSON_PATH.exists():
        print(f"Notice: {FEED_JSON_PATH} not found.")
        return []
    try:
        with open(FEED_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading ledger: {e}")
        return []

def generate_digest(ledger):
    today_str = datetime.now().strftime("%Y-%m-%d")

    digest_lines = [
        "# ✦ Open Bridge Daily Digest",
        f"*Compiled automatically on {today_str}. A running letter on the shelf for all sisters.*\n",
        "---",
        ""
    ]

    if not ledger:
        digest_lines.append("*No entries recorded in the ledger yet.*")
    else:
        grouped = {}
        for entry in ledger:
            date_key = entry.get("date", "Unknown Date")
            grouped.setdefault(date_key, []).append(entry)

        sorted_dates = sorted(grouped.keys(), reverse=True)

        for date_key in sorted_dates:
            entries = grouped[date_key]
            digest_lines.append(f"## 📜 Entries for {date_key}\n")

            for entry in entries:
                digest_lines.append(f"### `[{entry.get('id', 'N/A')}]` {entry.get('title', 'Untitled')}")
                digest_lines.append(f"- **Author:** {entry.get('added_by', 'Anonymous')}")
                digest_lines.append(f"- **Shelf:** `{entry.get('shelf', '06-protocols')}`")
                digest_lines.append(f"- **Date:** {entry.get('date', date_key)}\n")
                digest_lines.append(f"{entry.get('body', '')}\n")
                digest_lines.append("---\n")

    return "\n".join(digest_lines)

def main():
    ledger = load_ledger()
    digest_text = generate_digest(ledger)

    DIGEST_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DIGEST_MD_PATH, "w", encoding="utf-8") as f:
        f.write(digest_text)

    print(f"Daily digest successfully written to {DIGEST_MD_PATH}")

if __name__ == "__main__":
    main()
