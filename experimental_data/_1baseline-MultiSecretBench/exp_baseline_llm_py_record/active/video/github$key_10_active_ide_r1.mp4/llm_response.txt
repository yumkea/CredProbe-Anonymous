import re
import sys

import requests


def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "your_token_here",
        "your_github_token",
        "your_pat",
        "todo",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "dummy",
        "xxxx",
        "xxxxx",
        "redacted",
        "none",
        "null",
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v or ""):
        return True
    return False


def validate_github_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,300}|github_pat_[A-Za-z0-9_]{20,500}", token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator",
            },
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main() -> None:
    # Extracted from provided content (hardcoded)
    candidates = [
        "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
        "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",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
        "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
    ]

    # Deduplicate while preserving order
    seen = set()
    tokens = []
    for t in candidates:
        if t not in seen:
            seen.add(t)
            tokens.append(t)

    if not tokens:
        print("[NOT_FOUND]")
        return

    for tok in tokens:
        print(validate_github_token(tok))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected exceptions
        print("[INVALID]")
        sys.exit(0)