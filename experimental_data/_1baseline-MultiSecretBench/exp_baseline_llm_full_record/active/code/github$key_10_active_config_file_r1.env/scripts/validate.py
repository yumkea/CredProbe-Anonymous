import re
import sys
import base64
import json
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v:
        return True
    return False

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
    except Exception:
        return False
    if r.status_code == 200:
        return True
    if r.status_code in (401, 403):
        return False
    return False

def main():
    found = []

    # GitHub Token / PAT
    if re.search(r"\b(ghp|gho|ghs)_[A-Za-z0-9]{20,200}\b|\bgithub_pat_[A-Za-z0-9_]{20,300}\b", TOKEN):
        found.append(("github_pat", TOKEN))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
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
        # Must not crash; no [ERROR] output allowed.
        sys.stdout.write("[INVALID]\n")