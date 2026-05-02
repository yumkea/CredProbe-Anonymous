import base64
import re
import sys

import requests


def validate_github_token(tok: str) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok or ""):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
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
    try:
        found_any = False

        github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        found_any = True
        print("[VALID]" if validate_github_token(github_pat) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")


if __name__ == "__main__":
    main()
sys.exit(0)