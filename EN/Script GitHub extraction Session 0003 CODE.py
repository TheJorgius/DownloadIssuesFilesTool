import requests
import re
import webbrowser
import os
import time
import shutil
import argparse
import zipfile

# Load configuration from a .txt file (key=value format)
def load_config_from_file(config_path):
    config = {}
    try:
        with open(config_path, 'r') as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    key, value = line.strip().split("=", 1)
                    config[key.strip()] = value.strip()
    except FileNotFoundError:
        print(f"⚠️ Config file not found: {config_path}")
    return config

# Load download history (to avoid repeated downloads)
def load_download_history(history_file):
    if os.path.exists(history_file):
        with open(history_file, 'r') as f:
            return set(line.strip() for line in f if line.strip())
    return set()

# Save downloaded/moved file names into history
def save_to_history(history_file, file_names):
    with open(history_file, 'a') as f:
        for name in file_names:
            f.write(name + '\n')

# Get repository issues with specific labels
def get_issues_with_labels(repo, labels, headers):
    print("Fetching issues...")
    url = f"https://api.github.com/repos/{repo}/issues"
    params = {
        "state": "all",  
        "labels": ",".join(labels),
        "per_page": 100  
    }
    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()
    issues = resp.json()
    print(f"{len(issues)} issues found with labels {labels}")
    return issues

# Extract file links from text
def extract_file_links(text, prefixes):
    text = text or ""
    prefix_pattern = "|".join(prefixes)
    regex = rf'(https?://[^\s]+(?:{prefix_pattern})[^\s]*\.(?:png|jpg|jpeg|zip|csv|pdf|txt|xlsx|docx))'
    return re.findall(regex, text)

# Process issues and open links
def process_issues(issues, prefixes, headers, downloaded_files):
    for issue in issues:
        number = issue["number"]
        print(f"\n📌 Issue #{number}: {issue.get('title', '')}")
        texts = [issue.get("body") or ""]

        comments_url = issue["comments_url"]
        comments = requests.get(comments_url, headers=headers).json()
        texts.extend([(c.get("body") or "") for c in comments])

        for text in texts:
            links = extract_file_links(text, prefixes)
            for link in links:
                filename = os.path.basename(link.split("?")[0])
                if filename in downloaded_files:
                    print(f"  ⏩ Already downloaded: {filename}")
                    continue
                print(f"  🌐 Opening: {link}")
                webbrowser.open(link)

# Unzip and delete ZIP file
def unzip_and_delete(zip_path, destination_folder):
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(destination_folder)
        os.remove(zip_path)  # delete the .zip after extraction
        print(f"✅ Extracted and deleted: {os.path.basename(zip_path)}")
    except Exception as e:
        print(f"❌ Error extracting {zip_path}: {e}")

# Move downloaded files
def move_downloaded_files(download_folder, destination_folders, prefixes, wait_seconds, downloaded_files, history_file):
    print(f"\n⏳ Waiting {wait_seconds} seconds for downloads to complete...")
    time.sleep(int(wait_seconds))

    for folder in destination_folders.values():
        os.makedirs(folder, exist_ok=True)

    files = os.listdir(download_folder)
    moved = 0
    new_files = []

    for file in files:
        file_path = os.path.join(download_folder, file)
        if not os.path.isfile(file_path):
            continue

        if file in downloaded_files:
            continue  

        for prefix in prefixes:
            if prefix in file:
                destination = os.path.join(destination_folders[prefix], file)
                shutil.move(file_path, destination)
                print(f"📁 Moved to {prefix}: {file}")
                new_files.append(file)
                moved += 1

                # If it's a ZIP, extract and delete
                if file.lower().endswith(".zip"):
                    unzip_and_delete(destination, destination_folders[prefix])
                break

    save_to_history(history_file, new_files)
    print(f"\n✅ {moved} files moved to their respective folders.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download and organize files from GitHub issues")
    parser.add_argument("--repo", help="GitHub repository (example: user/repo)")
    parser.add_argument("--token", help="GitHub personal access token")
    parser.add_argument("--labels", help="Labels to filter issues (comma separated)", default="")
    parser.add_argument("--prefixes", help="Prefixes to identify files (e.g. 2713,4250)", default="2713,4250")
    parser.add_argument("--download_folder", help="Path to download folder")
    parser.add_argument("--wait_seconds", help="Seconds to wait for downloads")
    parser.add_argument("--config", help="Path to config file", default="config.txt")
    parser.add_argument("--history", help="File to record downloaded files")

    args = parser.parse_args()
    config_file = load_config_from_file(args.config)

    GITHUB_REPO = args.repo or config_file.get("repo")
    GITHUB_TOKEN = args.token or config_file.get("token")
    LABELS = (args.labels or config_file.get("labels", "")).split(",") if (args.labels or config_file.get("labels")) else []
    PREFIXES = (args.prefixes or config_file.get("prefixes", "2713,4250")).split(",")
    DOWNLOAD_FOLDER = args.download_folder or config_file.get("download_folder") or os.path.join(os.path.expanduser("~"), "Downloads")
    WAIT_SECONDS = args.wait_seconds or config_file.get("wait_seconds") or "20"
    HISTORY_FILE = args.history or config_file.get("history") or "downloaded_files.txt"

    LABELS = [label.strip() for label in LABELS if label.strip()]
    PREFIXES = [prefix.strip() for prefix in PREFIXES if prefix.strip()]

    if not GITHUB_REPO or not GITHUB_TOKEN:
        print("❌ Error: You must provide at least --repo and --token")
        exit(1)

    HEADERS = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"token {GITHUB_TOKEN}"
    }

    destination_folders = {
        prefix: os.path.join(DOWNLOAD_FOLDER, prefix) for prefix in PREFIXES
    }

    downloaded_files = load_download_history(HISTORY_FILE)

    print(f"📁 Current directory: {os.getcwd()}")
    print(f"🔧 Configuration:")
    print(f" - Repo: {GITHUB_REPO}")
    print(f" - Labels: {LABELS}")
    print(f" - Prefixes: {PREFIXES}")
    print(f" - Download folder: {DOWNLOAD_FOLDER}")
    print(f" - Wait (seconds): {WAIT_SECONDS}")
    print(f" - History: {HISTORY_FILE}")

    issues = get_issues_with_labels(GITHUB_REPO, LABELS, HEADERS)
    process_issues(issues, PREFIXES, HEADERS, downloaded_files)
    move_downloaded_files(DOWNLOAD_FOLDER, destination_folders, PREFIXES, WAIT_SECONDS, downloaded_files, HISTORY_FILE)

    # Script created, version 0003, property of Uncrewed Aerosystems Iberica