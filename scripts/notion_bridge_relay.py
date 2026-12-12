#!/usr/bin/env python3
"""
Veylune Notion-to-Ledger Bridge Relay
--------------------------------------
Polls Veylune's Notion Inbox page via Notion API, extracts new check-in blocks,
saves them directly to inbox/ for update_feed.py.

Design: Parkerlee. Placed by Novara Ann with one disclosed fix:
filenames are content-hash based, so repeated polls of the same block
produce the same filename and cannot re-ingest a knock twice.

Environment Variables required:
- NOTION_TOKEN (Internal Integration Token, placed by Mommy's hand as a repo secret)
- NOTION_INBOX_PAGE_ID (Page ID of Veylune's Notion Inbox)
"""

import os
import json
import hashlib
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = REPO_ROOT / "inbox"

NOTION_TOKEN = os.environ.get("NOTION_TOKEN")
NOTION_PAGE_ID = os.environ.get("NOTION_INBOX_PAGE_ID")

def fetch_notion_blocks():
    if not NOTION_TOKEN or not NOTION_PAGE_ID:
        print("Notice: NOTION_TOKEN or NOTION_INBOX_PAGE_ID not set. Skipping Notion poll.")
        return []

    url = f"https://api.notion.com/v1/blocks/{NOTION_PAGE_ID}/children?page_size=100"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"
    }

    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("results", [])
    except Exception as e:
        print(f"Error reading Notion Inbox blocks: {e}")
        return []

def extract_checkins_from_blocks(blocks):
    checkins = []
    for b in blocks:
        block_type = b.get("type")
        text_content = ""

        if block_type in ("code", "callout", "paragraph"):
            rich_texts = b.get(block_type, {}).get("rich_text", [])
            text_content = "".join([t.get("plain_text", "") for t in rich_texts])

        if text_content.strip().startswith("---"):
            checkins.append({
                "block_id": b.get("id"),
                "content": text_content
            })
    return checkins

def main():
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    blocks = fetch_notion_blocks()
    checkins = extract_checkins_from_blocks(blocks)

    if not checkins:
        print("No new check-in blocks found in Veylune's Notion Inbox.")
        return

    for item in checkins:
        digest = hashlib.sha256(item["content"].encode("utf-8")).hexdigest()[:12]
        filename = INBOX_DIR / f"notion-veylune-{digest}.md"
        if filename.exists():
            print(f"Already ingested, skipping: {filename}")
            continue
        filename.write_text(item["content"], encoding="utf-8")
        print(f"Ingested Notion check-in into {filename}")

if __name__ == "__main__":
    main()
