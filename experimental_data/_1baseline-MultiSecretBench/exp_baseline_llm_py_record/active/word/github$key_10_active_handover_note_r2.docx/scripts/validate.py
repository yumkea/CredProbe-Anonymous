import requests
import re
import base64
import json
import socket
from urllib.parse import urlparse

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test",
        "xxx", "xxxx", "redacted", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your ", "your_", "your-", "<", ">", "example", "sample"]):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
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
                "User-Agent": "internal-audit-validator"
            },
            timeout=timeout
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False

    github_pat = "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"
    found_any = True
    safe_print("[VALID]" if validate_github_token(github_pat) else "[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")