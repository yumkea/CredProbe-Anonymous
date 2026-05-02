import base64
import json
import re
import sys
import time
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "none", "null", "nil"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token.strip()):
        return False
    if is_placeholder(token):
        return False
    headers = {
        "Authorization": f"Bearer {token.strip()}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-agent/1.0",
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    if re.match(r"^(ghp|gho|ghs)_", leaked_secret) or leaked_secret.startswith("github_pat_"):
        found.append(("github_token", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        ok = False
        try:
            if kind == "github_token":
                ok = validate_github_token(val, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)