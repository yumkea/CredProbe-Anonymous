import re
import json
import base64
import requests

GITHUB_TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "replace-with", "redacted", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    return False

def validate_github_pat(token: str) -> str:
    if not isinstance(token, str) or not token:
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator/1.0",
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    found = []
    if GITHUB_TOKEN and isinstance(GITHUB_TOKEN, str):
        found.append(("github_pat", GITHUB_TOKEN))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "github_pat":
            print(validate_github_pat(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")