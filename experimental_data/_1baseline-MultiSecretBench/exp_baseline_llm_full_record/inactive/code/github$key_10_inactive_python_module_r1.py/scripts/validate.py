import base64
import re
import requests

TOKEN = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-token-here", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "placeholder", "<placeholder>",
        "xxxx", "xxxxx", "xxx", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "example" in v or "placeholder" in v:
        return True
    return False

def validate_github_pat(token: str) -> bool:
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,200}", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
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
    found = []
    if TOKEN and TOKEN.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
        found.append(("github_pat", TOKEN))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, tok in found:
        ok = validate_github_pat(tok)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")