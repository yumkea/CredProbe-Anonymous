import re
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    s_l = s.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "<placeholder>", "placeholder", "todo", "example", "sample", "test", "dummy", "inactive"
    ]
    return any(p in s_l for p in placeholders)

def validate_github_token(token: str) -> bool:
    try:
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}", token.strip()):
            return False
        if is_placeholder(token):
            return False
        headers = {
            "Authorization": f"Bearer {token.strip()}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    results = []

    # Extracted from provided file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    # Detect GitHub PAT
    if github_pat and github_pat.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        found_any = True
        results.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for any unexpected runtime issues
        print("[INVALID]")