import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "xxxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "changeme", "placeholder"]):
        return True
    return False


def validate_github_token(tok: str) -> str:
    if not (tok.startswith(("ghp_", "gho_", "ghs_", "github_pat_")) and len(tok) >= 20):
        return "[INVALID]"
    if is_placeholder(tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator/1.0",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates(text: str):
    found = []
    # GitHub token
    for m in re.finditer(r"\b(ghp_[A-Za-z0-9]{20,255}|gho_[A-Za-z0-9]{20,255}|ghs_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255})\b", text):
        found.append(("github_token", m.group(1)))
    return found


def main():
    text = r"""user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=GitHub Personal Access Token
[debug] status=active
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
    candidates = extract_candidates(text)
    if not candidates:
        print("[NOT_FOUND]")
        return

    for typ, val in candidates:
        if typ == "github_token":
            print(validate_github_token(val))
        else:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected errors, output INVALID for a single line.
        try:
            print("[INVALID]")
        except Exception:
            pass