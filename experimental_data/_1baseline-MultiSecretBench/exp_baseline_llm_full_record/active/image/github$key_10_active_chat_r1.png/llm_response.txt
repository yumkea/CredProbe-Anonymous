import base64
import json
import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token here", "your_token_here", "todo", "tbd", "xxx", "xxxx", "placeholder",
        "<placeholder>", "example", "sample", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    if v.strip("<>") in placeholders:
        return True
    return False

def validate_github_token(token: str) -> bool:
    if is_placeholder(token) or len(token) < 20:
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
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

    github_pat = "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"
    findings.append(("github_pat", github_pat))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "github_pat":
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
        sys.exit(0)