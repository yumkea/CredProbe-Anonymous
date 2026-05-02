import base64
import json
import re
import sys
import time

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "yourtokenhere",
        "your_token_here",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "dummy",
        "sample",
        "xxxx",
        "xxxxx",
        "xxx",
        "redacted",
        "replace_me",
        "replace-me",
        "not_a_real_key",
        "inactive",
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "changeme" in v or "your_" in v:
        return True
    return False


def validate_github_token(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"},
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

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    findings.append(("github_token", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "github_token":
                ok = validate_github_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")