import base64
import re
import sys
import json

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token:
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{10,255}", token):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    found = []

    # Extracted from provided file content
    leaked_secret = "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"

    # Detect GitHub token
    if re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}", leaked_secret) or leaked_secret.startswith("github_pat_"):
        found.append(("github_token", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "github_token":
                ok = validate_github_token(val, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")