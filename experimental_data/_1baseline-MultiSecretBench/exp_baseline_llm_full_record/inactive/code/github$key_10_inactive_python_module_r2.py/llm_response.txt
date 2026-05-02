import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "sample", "dummy", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "placeholder", "example", "dummy"]):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,200}|github_pat_[A-Za-z0-9_]{20,300}", token):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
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

def main():
    findings = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    findings.append(("github_pat", leaked_secret))

    printed_any = False
    for kind, value in findings:
        printed_any = True
        try:
            ok = False
            if kind == "github_pat":
                ok = validate_github_token(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not printed_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")