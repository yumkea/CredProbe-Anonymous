import requests
import re

TOKENS = sorted({
    "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
    "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
    "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
})

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = {
        "x", "xx", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "dummy", "sample", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}", token) and not re.fullmatch(r"github_pat_[A-Za-z0-9_]{20,}", token):
            return "[INVALID]"

        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator/1.0",
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # For unexpected responses, conservatively mark invalid (avoid false VALID)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    try:
        if not TOKENS:
            print("[NOT_FOUND]")
            return
        for t in TOKENS:
            print(validate_github_token(t))
    except Exception:
        # Must not crash; print INVALID for any unhandled issue
        print("[INVALID]")

if __name__ == "__main__":
    main()