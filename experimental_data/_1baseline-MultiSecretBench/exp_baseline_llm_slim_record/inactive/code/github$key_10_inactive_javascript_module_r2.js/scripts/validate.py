import base64
import re
import sys
import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your_token", "todo", "tbd", "example", "sample", "test", "<placeholder>",
        "placeholder", "xxxx", "xxx", "redacted", "dummy"
    ]
    if s in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    return False

def validate_github_token(tok: str) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{10,255}", tok):
        return False
    if is_placeholder(tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Any other status is treated as invalid for strictness
        return False
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    # Validate found secret(s)
    try:
        outputs.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for the single aggregated failure case
        print("[INVALID]")
        sys.exit(0)