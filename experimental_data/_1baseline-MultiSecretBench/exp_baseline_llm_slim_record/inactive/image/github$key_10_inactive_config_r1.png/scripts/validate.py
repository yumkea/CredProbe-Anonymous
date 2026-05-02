import re
import sys
import base64
import json
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(tok: str) -> str:
    if is_placeholder(tok):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,200}|github_pat_[A-Za-z0-9_]{20,400}", tok):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        found = []
        github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        found.append(("github_token", github_pat))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "github_token":
                sys.stdout.write(validate_github_token(val) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()