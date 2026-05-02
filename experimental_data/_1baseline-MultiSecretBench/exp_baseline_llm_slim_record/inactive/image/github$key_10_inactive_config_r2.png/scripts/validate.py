import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'")
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your_" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False

def validate_github_token(token: str) -> str:
    try:
        t = token.strip().strip('"').strip("'")
        if is_placeholder(t) or not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", t):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {t}",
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
    outputs = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    outputs.append(validate_github_token(leaked_secret))

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            if o not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                o = "[INVALID]"
            print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)