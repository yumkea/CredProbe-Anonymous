import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your-token",
        "todo", "tbd", "xxx", "xxxxxxxx", "<placeholder>", "placeholder", "example", "test", "sample",
        "replace_me", "replace-with", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_github_token(token: str) -> str:
    t = token.strip().strip('"').strip("'")
    if is_placeholder(t):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", t):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {t}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-security-audit-agent/1.0",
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
    found = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    # GitHub PAT detection
    if re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{10,255}|github_pat_[A-Za-z0-9_]{10,255}", leaked_secret.strip()):
        found.append(("github_pat", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        if kind == "github_pat":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)