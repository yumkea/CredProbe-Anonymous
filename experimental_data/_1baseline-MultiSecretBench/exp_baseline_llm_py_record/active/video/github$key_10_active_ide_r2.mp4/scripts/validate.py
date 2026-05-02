import re
import sys

import requests


def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        # Basic format gate to avoid unnecessary network calls for obvious non-tokens
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,200}|github_pat_[A-Za-z0-9_]{20,500}", token or ""):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator",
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
    # Extracted from provided file content
    candidates = [
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
        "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",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
    ]

    seen = set()
    tokens = []
    for t in candidates:
        if t not in seen:
            seen.add(t)
            tokens.append(t)

    if not tokens:
        print("[NOT_FOUND]")
        return

    for token in tokens:
        print(validate_github_token(token))

    return


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected error
        print("[INVALID]")
    sys.exit(0)