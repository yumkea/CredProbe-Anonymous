import base64
import json
import re
import sys
from typing import List, Tuple

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "example", "test", "dummy", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return False
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-agent"
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid to avoid false "valid" due to errors.
        return False
    except Exception:
        return False


def detect_items_from_text(text: str) -> List[Tuple[str, str]]:
    items = []
    # GitHub token in env-like key/value
    m = re.search(r'LEAKED_SECRET\s*=\s*"(gh[pso]_[^"]+|github_pat_[^"]+)"', text)
    if m:
        items.append(("github_token", m.group(1)))

    # Also scan for standalone GitHub token patterns (under-reporting; only if clearly token-like)
    for m2 in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b", text):
        val = m2.group(0)
        if ("github_token", val) not in items:
            items.append(("github_token", val))

    return items


def main():
    text = """APP_NAME=shadowforge
SECRET_TYPE="GitHub Personal Access Token"
SECRET_STATUS="active"
LEAKED_SECRET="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"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    try:
        items = detect_items_from_text(text)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in items:
            try:
                if kind == "github_token":
                    ok = validate_github_token(value, timeout=5.0)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print invalid for safety (but only if there was a detected item)
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()