import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your token here",
        "todo", "tbd", "example", "sample", "placeholder", "<placeholder>", "xxx", "redacted",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(token: str) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    if is_placeholder(token):
        return False
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit/1.0"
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
    found_any = False
    labels = []

    # Embedded credential(s) extracted from provided file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    if github_pat:
        found_any = True
        try:
            labels.append("[VALID]" if validate_github_token(github_pat) else "[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(labels) + ("\n" if labels else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for any detected item, otherwise NOT_FOUND.
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)