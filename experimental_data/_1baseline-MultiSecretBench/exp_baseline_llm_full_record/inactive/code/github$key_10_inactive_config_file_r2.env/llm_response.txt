import re
import sys
import base64
import json
import requests

TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-with", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x+", v):
        return True
    return False

def validate_github_token(tok: str) -> str:
    t = tok.strip().strip('"').strip("'")
    if is_placeholder(t) or len(t) < 10:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", t):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {t}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-security-audit-agent"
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

def main():
    findings = []

    if TOKEN and re.search(r"\b(ghp_|gho_|ghs_|github_pat_)", TOKEN):
        findings.append(("github_token", TOKEN))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "github_token":
            print(validate_github_token(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)