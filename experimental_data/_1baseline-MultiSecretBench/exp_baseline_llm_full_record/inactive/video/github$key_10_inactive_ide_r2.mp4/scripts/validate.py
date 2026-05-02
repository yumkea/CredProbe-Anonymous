import re
import sys
import requests

TOKENS = [
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
]

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "example" in v and len(v) < 25:
        return True
    return False

def validate_github_token(tok: str, timeout: float = 5.0) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}", tok) and not tok.startswith("github_pat_"):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    try:
        found = []
        for t in TOKENS:
            if t and t not in found:
                found.append(t)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for tok in found:
            ok = validate_github_token(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not raise; treat as invalid for all detected items
        try:
            if TOKENS:
                for _ in range(len(set(TOKENS))):
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()