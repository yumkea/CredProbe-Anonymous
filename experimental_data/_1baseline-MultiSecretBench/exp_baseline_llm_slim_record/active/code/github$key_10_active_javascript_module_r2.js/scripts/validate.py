import re
import sys
import base64
import json

import requests


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "replace_me", "replace-me", "dummy",
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v:
        return True
    return False


def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    findings = []

    leaked_secret = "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"
    findings.append(("github_pat", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "github_pat":
                ok = validate_github_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)