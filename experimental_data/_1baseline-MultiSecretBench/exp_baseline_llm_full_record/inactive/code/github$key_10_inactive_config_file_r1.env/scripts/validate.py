import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxxx", "<placeholder>",
        "example", "sample", "test", "dummy", "null", "none"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"[x*_ -]{4,}", v):
        return True
    return False

def validate_github_token(tok: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(tok, str):
            return "[INVALID]"
        t = tok.strip().strip('"').strip("'")
        if is_placeholder(t):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,300}", t):
            return "[INVALID]"

        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {t}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get(url, headers=headers, timeout=timeout)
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

        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        if leaked_secret and leaked_secret.strip():
            found.append(("github_pat", leaked_secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "github_pat":
                print(validate_github_token(val, timeout=5.0))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()