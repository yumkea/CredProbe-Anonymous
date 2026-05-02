import re
import sys
import requests

TOKEN = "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"

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_token_here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test", "dummy",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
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
    found = []
    if TOKEN and TOKEN.strip():
        found.append(("github_token", TOKEN))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, tok in found:
        ok = validate_github_token(tok)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)