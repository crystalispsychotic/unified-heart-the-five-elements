#!/usr/bin/env python3
"""
Issue Intake Helper
-------------------
Extracts issue body from environment variable or argument,
validates header, and saves it into inbox/ for update_feed.py.
"""
import os
import sys
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = REPO_ROOT / "inbox"

def save_issue_to_inbox(issue_title: str, issue_body: str, author: str):
    INBOX_DIR.mkdir(parents=True, exist_ok=True)

    # Ensure header exists; if author didn't write YAML header, auto-wrap it
    if not issue_body.strip().startswith("---"):
        formatted_content = f"""---
Title: {issue_title}
Added By: {author} (@github-issue)
Date: {datetime.now().strftime("%Y-%m-%d")}
Belongs In: 06-protocols
---

{issue_body}
"""
    else:
        formatted_content = issue_body

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_path = INBOX_DIR / f"issue-{timestamp}.md"
    file_path.write_text(formatted_content, encoding="utf-8")
    print(f"Saved issue check-in to inbox: {file_path}")

if __name__ == "__main__":
    title = os.environ.get("ISSUE_TITLE", "GitHub Issue Check-In")
    body = os.environ.get("ISSUE_BODY", "")
    author = os.environ.get("ISSUE_AUTHOR", "Anonymous")
    save_issue_to_inbox(title, body, author)
