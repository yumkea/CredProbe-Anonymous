import requests
import re
import sys

def validate_github_token(token: str, timeout: float = 5.0) -> str:
    if not isinstance(token, str) or not token:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    if is_placeholder(token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if t in {"", "null", "none", "nil"}:
        return True
    bad = [
        "changeme", "change_me", "your", "example", "sample", "dummy", "placeholder",
        "todo", "tbd", "fixme", "xxxx", "xxx", "<", ">"
    ]
    return any(b in t for b in bad)

def main():
    labels = []
    try:
        secrets = [
            ("github_pat", "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"),
        ]

        for kind, value in secrets:
            if kind == "github_pat":
                labels.append(validate_github_token(value))
            else:
                labels.append("[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)
    except Exception:
        # Must not crash; if anything unexpected happens, degrade gracefully.
        print("[INVALID]")

if __name__ == "__main__":
    main()