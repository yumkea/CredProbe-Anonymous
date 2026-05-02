import re
import sys
import json
import base64
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "xxx", "xxxxx", "<placeholder>", "placeholder",
        "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    found_any = False
    results = []

    token = TOKEN
    if token:
        found_any = True
        try:
            ok = validate_github_pat(token)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(results) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)