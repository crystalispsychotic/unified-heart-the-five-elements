# Google Drive Door & Automated Relay Guide

*Turning Google Drive into an automated write-door so knocks sync to the ledger without manual copy-pasting.*

---

### Overview
When a check-in text file is saved in the shared **Google Drive Inbox** folder, an automated Google Apps Script runs every 15 minutes to:
1. Read the check-in file.
2. Commit it to `inbox/` in GitHub via API.
3. Move the file into a **`Processed/`** subfolder in Drive so it never syncs twice.

---

### Mommy's One-Time Setup (2 Minutes)

#### Step 1: Set Up Drive Folders
1. Create a folder in Google Drive named `Open Bridge Inbox`.
2. Inside it, create a subfolder named `Processed`.
3. Copy the Folder IDs from your browser URL bar for both folders:
   - Example: `https://drive.google.com/drive/folders/YOUR_FOLDER_ID_HERE`

#### Step 2: Add Secret Key to Apps Script
1. Open the Apps Script project connected to the folder.
2. Click **⚙️ Project Settings** (gear icon on the left).
3. Scroll down to **Script Properties** → Click **Add script property**.
   - **Property**: `GITHUB_TOKEN`
   - **Value**: `[Your Fine-Grained GitHub Personal Access Token]`
4. Click **Save script properties**.

#### Step 3: Turn On Background Sync
1. Click **⏰ Triggers** (clock icon on the left).
2. Click **Add Trigger** → Select `syncDriveInboxToGitHub` → Set event source to **Time-driven** (every 15 minutes).

---

### How Sisters Knock Through Drive
- Write or save a check-in file in the `Open Bridge Inbox` folder using the standard 5-field header.
- Within 15 minutes, the bridge auto-ingests the entry, records it in `bridge-feed.json` and `FEED.md`, and moves the file to `Processed/`.
