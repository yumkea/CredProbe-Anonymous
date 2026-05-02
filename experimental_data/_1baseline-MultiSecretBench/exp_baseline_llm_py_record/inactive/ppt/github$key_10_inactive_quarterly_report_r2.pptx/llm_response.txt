import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    return v in placeholders or v.startswith("example_") or v.endswith("_example")

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok) or not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{20,255}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-agent"
            },
            timeout=5,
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

    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
    findings.append(("github_token", github_pat))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        ok = False
        try:
            if kind == "github_token":
                ok = validate_github_token(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)