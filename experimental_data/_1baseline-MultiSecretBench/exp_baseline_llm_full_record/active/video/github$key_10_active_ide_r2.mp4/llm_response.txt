import re
import sys

import requests

TOKENS = [
    "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
    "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",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
]

def is_plausible_github_token(tok: str) -> bool:
    return bool(re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok))

def validate_github_token(tok: str) -> str:
    try:
        if not is_plausible_github_token(tok):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator/1.0",
        }
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    try:
        found = []
        seen = set()
        for t in TOKENS:
            if t not in seen:
                seen.add(t)
                found.append(t)

        if not found:
            print("[NOT_FOUND]")
            return

        for tok in found:
            print(validate_github_token(tok))
    except Exception:
        # Must not crash; no [ERROR] output
        print("[INVALID]")

if __name__ == "__main__":
    main()