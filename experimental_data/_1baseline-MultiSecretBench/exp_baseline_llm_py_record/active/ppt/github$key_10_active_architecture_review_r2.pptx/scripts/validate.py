import re
import base64
import json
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
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "your_token_here", "yourpassword", "your_password",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxxx", "<placeholder>",
        "placeholder", "redacted", "none", "null"
    ]
    if v in placeholders:
        return True
    if "placeholder" in v or "changeme" in v or "your_" in v:
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator/1.0",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    github_pat = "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"
    findings.append(("github_token", github_pat))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_token":
            print(validate_github_token(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")