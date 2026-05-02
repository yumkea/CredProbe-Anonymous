import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "placeholder", "<placeholder>",
        "todo", "tbd", "example", "sample", "test", "dummy", "xxx", "xxxx", "redacted"
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot confirm usability)
        return False
    except Exception:
        return False


def detect_secrets(text: str):
    found = []

    # Explicit leaked secret line
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        found.append(("github_token", m.group(1).strip()))

    # Generic GitHub token patterns anywhere
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,255}\b|\bgithub_pat_[A-Za-z0-9_]{20,255}\b", text):
        val = m.group(0)
        if ("github_token", val) not in found:
            found.append(("github_token", val))

    return found


def main():
    try:
        file_text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="GitHub Personal Access Token"
SECRET_STATUS="active"
LEAKED_SECRET="ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        secrets = detect_secrets(file_text)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, value in secrets:
            if kind == "github_token":
                ok = validate_github_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print invalid for any unhandled error
        try:
            print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()