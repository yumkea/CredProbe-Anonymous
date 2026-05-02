import base64
import json
import re
import sys
import time

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your_token_here",
        "your-secret",
        "your_secret",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "xxx",
        "xxxx",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if "example" in v or "placeholder" in v or "your_" in v:
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found_any = False
    results = []

    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    found_any = True
    results.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in results:
        sys.stdout.write(line + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)