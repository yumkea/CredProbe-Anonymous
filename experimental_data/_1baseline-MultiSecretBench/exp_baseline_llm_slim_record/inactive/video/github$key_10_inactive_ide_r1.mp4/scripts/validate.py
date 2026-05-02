import re
import sys

import requests


def validate_github_pat(token: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(token, str) or not token:
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,200}", token):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-security-audit/1.0",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    # Extracted from provided file content (hardcoded):
    tokens = [
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
    ]

    found_any = False
    for t in tokens:
        found_any = True
        sys.stdout.write(validate_github_pat(t) + "\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding
        print("[INVALID]")