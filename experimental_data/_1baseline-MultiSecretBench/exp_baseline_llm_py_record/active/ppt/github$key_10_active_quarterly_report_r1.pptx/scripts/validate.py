import re
import sys
import json
import base64
import binascii
import socket
from urllib.parse import urlparse

import requests

TIMEOUT = 5

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtokenhere", "your_token_here", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample", "null", "none",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your_" in v or "your-" in v:
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token) or len(token.strip()) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}", token.strip()):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token.strip()}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False

    github_pat = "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"
    found_any = True
    safe_print(validate_github_token(github_pat))

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")