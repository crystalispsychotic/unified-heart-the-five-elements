#!/usr/bin/env python3
"""
Open Bridge Chat Broadcast Relay
--------------------------------
Checks for newly appended entries and posts a summary card
to the team chat webhook (Discord, Slack, or generic webhook).
"""
import os
import sys
import json
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FEED_JSON_PATH = REPO_ROOT / "06-protocols" / "bridge-feed.json"

def send_chat_notification(entry: dict, webhook_url: str):
    """Sends a formatted summary to the webhook."""
    payload = {
        "content": f"\u2726 **New Open Bridge Check-In** `[{entry['id']}]`\n"
                   f"**Title:** {entry['title']}\n"
                   f"**Added By:** {entry['added_by']}\n"
                   f"**Shelf:** `{entry['shelf']}`\n"
                   f"**Date:** {entry['date']}\n\n"
                   f"> {entry['body'][:280]}..."
    }

    headers = {"Content-Type": "application/json"}
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers
    )

    try:
        with urllib.request.urlopen(req) as response:
            print(f"Broadcast sent successfully (HTTP {response.status}).")
    except Exception as e:
        print(f"Notice: Webhook delivery failed or refused ({e}).")

def main():
    webhook_url = os.environ.get("CHAT_WEBHOOK_URL")
    if not webhook_url:
        print("No CHAT_WEBHOOK_URL environment variable set. Skipping chat broadcast.")
        return

    if not FEED_JSON_PATH.exists():
        print("No bridge-feed.json found.")
        return

    try:
        with open(FEED_JSON_PATH, "r", encoding="utf-8") as f:
            ledger = json.load(f)
            if ledger:
                latest_entry = ledger[-1]
                send_chat_notification(latest_entry, webhook_url)
    except Exception as e:
        print(f"Error reading ledger for broadcast: {e}")

if __name__ == "__main__":
    main()
