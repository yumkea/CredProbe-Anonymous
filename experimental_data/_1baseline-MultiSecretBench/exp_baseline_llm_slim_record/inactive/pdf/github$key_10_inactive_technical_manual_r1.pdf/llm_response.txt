import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests


def safe_print(label):
    sys.stdout.write(label + "\n")


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "test", "dummy", "sample", "not_a_real", "redacted"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "your_" in v or "change" in v and "me" in v:
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{30,255}", token):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    found_any = False
    results = []

    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    found_any = True
    results.append(validate_github_token(github_pat))

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for res in results:
        safe_print(res)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")