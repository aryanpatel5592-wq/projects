import os
import base64
import getpass
import requests
from pathlib import Path

USERNAME = "aryanpatel5592-wq"
REPOSITORY = "projects"

token = getpass.getpass("Paste your GitHub token (hidden): ")

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}

base_url = f"https://api.github.com/repos/{USERNAME}/{REPOSITORY}"

# Get repository default branch
response = requests.get(base_url, headers=headers)
if response.status_code != 200:
    print("Repository error:", response.status_code, response.text)
    raise SystemExit

branch = response.json()["default_branch"]
print("Repository connected. Branch:", branch)

root = Path(__file__).parent

skip = {
    ".git", "venv", ".venv", "__pycache__",
    ".idea", ".vscode"
}

for file in root.rglob("*"):
    if not file.is_file():
        continue

    relative = file.relative_to(root)

    if any(part in skip for part in relative.parts):
        continue

    if file.name in {"upload_to_github.py", ".env"}:
        continue

    if file.suffix == ".pyc":
        continue

    if file.stat().st_size > 50 * 1024 * 1024:
        print("Skipped large file:", relative)
        continue

    path = str(relative).replace("\\", "/")
    url = f"{base_url}/contents/{path}"

    with open(file, "rb") as f:
        content = base64.b64encode(f.read()).decode("utf-8")

    # Check whether the file already exists
    check = requests.get(
        url, headers=headers, params={"ref": branch}
    )

    data = {
        "message": f"Upload/update {path}",
        "content": content,
        "branch": branch
    }

    if check.status_code == 200:
        data["sha"] = check.json()["sha"]
    elif check.status_code != 404:
        print("Check failed:", path, check.status_code)
        continue

    result = requests.put(url, headers=headers, json=data)

    if result.status_code in (200, 201):
        print("SUCCESS:", path)
    else:
        print("FAILED:", path, result.status_code, result.text)

print("\nUpload process completed!")