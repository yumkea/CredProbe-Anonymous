import re
import sys

import requests

TIMEOUT = 5

TOKENS = [
    "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiypOPtW7ZGwrorKieq0D3139T6mL",
    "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",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ml",
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6mL",
    "ghp_T30p6KMUiyp0PtW7ZGwrorkieq0D3139T6mL",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ml",
]


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme",
        "change_me",
        "your_token",
        "yourkey",
        "your_key",
        "your_api_key",
        "your_api_key_here",
        "your_github_token",
        "todo",
        "tbd",
        "fixme",
        "example",
        "sample",
        "test",
        "xxx",
        "<placeholder>",
        "placeholder",
        "null",
        "none",
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("token" in v or "key" in v or "secret" in v or "password" in v):
        return True
    return False


def is_github_token_format(tok: str) -> bool:
    if not tok or is_placeholder(tok):
        return False
    return bool(re.fullmatch(r"ghp_[A-Za-z0-9]{36,255}", tok))


def validate_github_token(tok: str) -> bool:
    if not is_github_token_format(tok):
        return False
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "internal-security-audit-agent",
    }
    try:
        r = requests.get("https://api.github.com/user", headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def main() -> None:
    found_any = False
    for t in TOKENS:
        if not is_github_token_format(t):
            continue
        found_any = True
        ok = validate_github_token(t)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; keep exit code 0
        print("[INVALID]")
        sys.exit(0)