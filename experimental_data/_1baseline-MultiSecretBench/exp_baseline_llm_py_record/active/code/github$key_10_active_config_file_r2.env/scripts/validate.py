import re
import sys
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    # GitHub REST API: GET /user requires authentication
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-agent/1.0",
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses treated as invalid (cannot verify usable)
        return False
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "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"

    # Detect GitHub token patterns (ghp_/gho_/ghs_/github_pat_)
    if isinstance(leaked_secret, str) and re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", leaked_secret.strip()):
        found.append(("github_token", leaked_secret.strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if is_placeholder(value) or len(value.strip()) < 8:
                print("[INVALID]")
                continue

            if kind == "github_token":
                ok = validate_github_token(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)