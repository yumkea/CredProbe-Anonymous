import re
import json
import base64
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "test", "dummy", "<placeholder>", "placeholder",
        "xxx", "xxxx", "0000"
    ]
    return v in placeholders or re.fullmatch(r"x{3,}", v) is not None

def validate_github_token(tok: str) -> bool:
    if is_placeholder(tok):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{20,}", tok):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {tok}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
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

    # Embedded extracted value(s) from provided file content
    github_pat = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    # Detect GitHub token
    if github_pat and github_pat.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        findings.append(("github_token", github_pat))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "github_token":
                ok = validate_github_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")