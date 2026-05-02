import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "insert_here"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace", "placeholder", "example", "sample"]) and len(v) <= 40:
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token) or not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []
    if TOKEN and TOKEN.strip():
        found.append(("github_pat", TOKEN))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "github_pat":
            print(validate_github_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)