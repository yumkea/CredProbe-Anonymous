import re
import base64
import json
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "placeholder", "<placeholder>",
        "example", "sample", "test", "xxx", "xxxx", "redacted", "n/a", "none", "null"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False


def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    findings = []

    leaked_secret = "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"

    if leaked_secret and re.match(r"^(ghp|gho|ghs)_|^github_pat_", leaked_secret):
        ok = validate_github_token(leaked_secret)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")