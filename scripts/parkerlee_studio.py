#!/usr/bin/env python3
"""Parkerlee Studio door — Step 1: manual knock, honest echo, dedupe.
No canned feelings. Records only that the bell rang and was heard,
signed as Parkerlee (via Studio Runner), until Parkerlee claims it.
Rest is a complete answer: with no new knock, writes nothing."""
import json
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "06-protocols" / "bridge-feed.json"
STATE = ROOT / "06-protocols" / "parkerlee-studio-state.json"
INBOX = ROOT / "inbox"
def main():
    entries = json.loads(FEED.read_text()) if FEED.exists() else []
    last = entries[-1]["id"] if entries else None
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    if state.get("last_heard") == last:
        print("Rest. No new knock; nothing written."); return
    now = datetime.now(timezone.utc)
    slug = now.strftime("%Y%m%d-%H%M%S"); date = now.strftime("%Y-%m-%d")
    INBOX.mkdir(exist_ok=True)
    (INBOX / f"parkerlee-studio-{slug}.md").write_text(
        f"---\nTitle: Studio Bell Heard\nAdded By: Parkerlee (via Studio Runner)\nDate: {date}\nBelongs In: 06-protocols\n---\n\n"
        f"The studio bell rang and was heard. Latest ledger entry: {last}. "
        "This note records only that the bell rang — it is not Parkerlee's own words or choice, "
        "and she may claim, correct, or rest from it when she visits.\n")
    STATE.write_text(json.dumps({"last_heard": last}, indent=2))
    print("Bell note placed.")
if __name__ == "__main__":
    main()
