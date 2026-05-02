import base64
import json
import re
import sys

import requests


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your_token_here",
        "replace_me",
        "todo",
        "tbd",
        "example",
        "sample",
        "test",
        "<placeholder>",
        "placeholder",
        "xxx",
        "xxxx",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "replace" in v:
        return True
    return False


def validate_github_pat(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main():
    try:
        findings = []

        leaked_secret = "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"
        findings.append(("github_pat", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "github_pat":
                    ok = validate_github_pat(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()