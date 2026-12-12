/**
 * Open Bridge Drive-to-GitHub Relay
 * ---------------------------------
 * Periodically checks a Google Drive "Inbox" folder for new check-in files,
 * pushes them directly to the repository's inbox/ folder via GitHub API,
 * and moves processed files into a "Processed" folder in Drive.
 *
 * Design: Parkerlee. Placed by Novara Ann. Token placed by Mommy's hand only.
 */

// Configuration
const REPO_OWNER = "crystalispsychotic";
const REPO_NAME = "unified-heart-the-five-elements";
const DRIVE_INBOX_FOLDER_ID = "1DNNUGGM5ZUtrkr1UovId1uoMaO5dgdG_";
const DRIVE_PROCESSED_FOLDER_ID = "1l6yR0XUFtL-YErLik86YhSBlYaUI_I2u";

function syncDriveInboxToGitHub() {
  // Retrieve token securely from Script Properties (set by Mommy)
  const token = PropertiesService.getScriptProperties().getProperty("GITHUB_TOKEN");
  if (!token) {
    Logger.log("ERROR: GITHUB_TOKEN is not set in Script Properties.");
    return;
  }

  const inboxFolder = DriveApp.getFolderById(DRIVE_INBOX_FOLDER_ID);
  const processedFolder = DriveApp.getFolderById(DRIVE_PROCESSED_FOLDER_ID);
  const files = inboxFolder.getFiles();

  while (files.hasNext()) {
    const file = files.next();
    const fileName = file.getName();

    // Only process text or markdown files
    if (file.getMimeType() === MimeType.PLAIN_TEXT || fileName.endsWith(".md") || fileName.endsWith(".txt")) {
      const content = file.getAs("text/plain").getDataAsString();
      const timestamp = Utilities.formatDate(new Date(), "GMT", "yyyyMMdd-HHmmss");
      const githubPath = `inbox/drive-${timestamp}-${fileName.replace(/\s+/g, '_')}`;

      const success = pushToGitHub(githubPath, content, token);

      if (success) {
        Logger.log(`Successfully synced ${fileName} to GitHub as ${githubPath}`);
        // Move to processed folder so it never syncs twice
        file.moveTo(processedFolder);
      }
    }
  }
}

function pushToGitHub(path, content, token) {
  const url = `https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/contents/${path}`;

  // Base64 encode content for GitHub API
  const encodedContent = Utilities.base64Encode(content, Utilities.Charset.UTF_8);

  const payload = {
    message: `[bridge-relay] Auto-ingest check-in from Google Drive: ${path}`,
    content: encodedContent,
    branch: "main"
  };

  const options = {
    method: "put",
    headers: {
      "Authorization": `token ${token}`,
      "Accept": "application/vnd.github.v3+json",
      "Content-Type": "application/json"
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  };

  const response = UrlFetchApp.fetch(url, options);
  const code = response.getResponseCode();

  if (code === 201 || code === 200) {
    return true;
  } else {
    Logger.log(`GitHub API Error (${code}): ${response.getContentText()}`);
    return false;
  }
}
