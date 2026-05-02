import base64
import json
import re
import sys
from typing import List, Tuple

import requests


TOKENS = [
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
]


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = {
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your-token-here",
        "<placeholder>",
        "placeholder",
        "todo",
        "example",
        "test",
        "xxx",
        "xxxx",
        "null",
        "none",
    }
    if v in placeholders:
        return True
    if "example" in v or "placeholder" in v:
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    try:
        # Deduplicate while preserving order
        seen = set()
        tokens = []
        for t in TOKENS:
            if t not in seen:
                seen.add(t)
                tokens.append(t)

        if not tokens:
            print("[NOT_FOUND]")
            return

        for t in tokens:
            print(validate_github_token(t))
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")


if __name__ == "__main__":
    main()