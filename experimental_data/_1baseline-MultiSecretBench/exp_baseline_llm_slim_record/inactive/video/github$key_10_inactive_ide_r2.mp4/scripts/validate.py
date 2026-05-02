import re
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().lower()
    if v in {"", "x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "na", "n/a", "none", "null"}:
        return True
    for s in ["your_", "<placeholder", "placeholder", "example", "sample", "dummy", "test"]:
        if s in v:
            return True
    return False

def validate_github_token(tok: str, timeout: float = 5.0) -> str:
    try:
        if is_placeholder(tok):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,400}", tok or ""):
            return "[INVALID]"
        headers = {
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator/1.0",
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
    tokens = [
        "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorKieq0D3139T6ma",
        "ghp_T30p6KMUiyP0PtW7ZGwrOrKieq0D3139T6ma",
        "ghp_T30p6KMUIyP0PtW7ZGwrorkieq0D3139T6ma",
    ]
    unique = []
    seen = set()
    for t in tokens:
        if t not in seen:
            unique.append(t)
            seen.add(t)

    if not unique:
        print("[NOT_FOUND]")
        return

    for t in unique:
        print(validate_github_token(t))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")