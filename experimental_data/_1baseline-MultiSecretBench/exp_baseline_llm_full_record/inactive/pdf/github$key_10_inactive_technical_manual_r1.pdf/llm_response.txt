import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in ("", "null", "none"):
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "yourkey", "your token", "your_token",
        "your_api_key", "yourapikey", "your api key", "todo", "tbd", "xxx", "xxxxx",
        "<placeholder>", "placeholder", "example", "sample", "test", "dummy"
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"[x\*]+", v):
        return True
    return False

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,400}", tok):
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
    outputs = []

    # Extracted from provided file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    if github_pat and github_pat.strip():
        found_any = True
        try:
            outputs.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID rather than raising.
        print("[INVALID]")
        sys.exit(0)