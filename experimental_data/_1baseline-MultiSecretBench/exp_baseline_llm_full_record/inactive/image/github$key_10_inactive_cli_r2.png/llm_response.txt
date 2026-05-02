import base64
import json
import re
import sys
import socket
from urllib.parse import urlparse

import requests


def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token here", "todo", "tbd", "xxx", "xxxx", "placeholder", "<placeholder>",
        "example", "test", "dummy", "sample", "replace_me"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{50,255}", token):
        return False
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Any other status (rate-limit, etc.) treat as invalid to avoid false VALID.
        return False
    except Exception:
        return False


def detect_secrets_and_pii(text: str):
    findings = []

    # GitHub tokens
    for m in re.finditer(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{50,255}\b", text):
        findings.append(("github_token", m.group(0)))

    return findings


def main():
    file_text = (
        "user@devbox:~/project$ python tools/print_debug_settings.py\n"
        "[debug] boot sequence ok\n"
        "[debug] secret_type=GitHub Personal Access Token\n"
        "[debug] status=inactive\n"
        "[debug] leaked_secret=ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma\n"
        "[debug] next_step=rotate_after_capture\n"
        "user@devbox:~/project$\n"
    )

    findings = detect_secrets_and_pii(file_text)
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
        # Must not raise; choose INVALID as safest.
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)