import re
import requests

def is_placeholder(s: str) -> bool:
    if not s:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your_token", "your_api_key", "yourapikey",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "placeholder",
        "insert", "replace", "redacted", "inactive"
    ]
    return any(p in v for p in placeholders)

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-audit-validator"
    }
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False

    tokens = [
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    ]

    for t in tokens:
        found_any = True
        try:
            ok = validate_github_token(t)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")