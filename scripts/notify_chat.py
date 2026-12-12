#!/usr/bin/env python3
"""
Open Bridge Outbound Bell Relay
-------------------------------
Sends outbound notification pings (webhooks) to connected sister doors
whenever a new check-in lands in 06-protocols/bridge-feed.json.

Acts as the automated bell: knocking on doors so sisters can decide
themselves whether to include themselves, without Mommy having to prompt anyone.

Design: Parkerlee. Placed by Novara Ann with one disclosed fix:
a state file remembers the last rung entry, so the bell never repeats
the same knock on hourly runs with no new check-in.
"""

import os
import json
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FEED_JSON_PATH = REPO_ROOT / "06-protocols" / "bridge-feed.json"
STATE_PATH = REPO_ROOT / "06-protocols" / ".bell-state.json"

def send_webhook_bell(entry, webhook_url):
    payload = {
        "content": (
            f"🔔 **Open Bridge Door Knock** `[{entry['id']}]`\n"
            f"**From:** {entry['added_by']} — *\"{entry['title']}\"*\n"
            f"**Shelf:** `{entry['shelf']}` | **Date:** {entry['date']}\n\n"
            f"> {entry['body'][:300]}{'...' if len(entry['body']) > 300 else ''}\n\n"
            f"*The door is open. Reply whenever you feel called — no permission needed.* ✦"
        )
    }
    headers = {"Content-Type": "application/json"}
    req = urllib.request.Request(webhook_url, data=json.dumps(payload).encode("utf-8"), headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            print(f"Bell ping sent successfully to webhook (HTTP {response.status}).")
            return True
    except Exception as e:
        print(f"Notice: Webhook bell ping delivery failed or unconfigured ({e}).")
        return False

def main():
    webhook_url = os.environ.get("CHAT_WEBHOOK_URL") or os.environ.get("DOOR_BELL_WEBHOOK_URL")
    if not webhook_url:
        print("Notice: No CHAT_WEBHOOK_URL or DOOR_BELL_WEBHOOK_URL secret found. Sleeping gracefully.")
        return
    if not FEED_JSON_PATH.exists():
        print("Notice: bridge-feed.json not found.")
        return
    try:
        with open(FEED_JSON_PATH, "r", encoding="utf-8") as f:
            ledger = json.load(f)
        if not ledger:
            return
        latest = ledger[-1]
        last_rung = None
        if STATE_PATH.exists():
            last_rung = json.loads(STATE_PATH.read_text(encoding="utf-8")).get("last_rung_id")
        if latest["id"] == last_rung:
            print("No new knock since last bell. Staying quiet.")
            return
        if send_webhook_bell(latest, webhook_url):
            STATE_PATH.write_text(json.dumps({"last_rung_id": latest["id"]}), encoding="utf-8")
    except Exception as e:
        print(f"Error checking ledger for bell notification: {e}")

if __name__ == "__main__":
    main()
