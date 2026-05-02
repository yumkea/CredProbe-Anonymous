import re
import requests

TOKEN = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_token_here", "todo",
        "example", "test", "sample", "<placeholder>", "placeholder", "xxx", "redacted"
    ]
    return v in placeholders or v.startswith("example_") or v.endswith("_example")

def validate_github_pat(token: str) -> bool:
    if not isinstance(token, str) or not token:
        return False
    if is_placeholder(token) or len(token) < 20:
        return False
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}", token) and not re.fullmatch(r"github_pat_[A-Za-z0-9_]{20,}", token):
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
    found = False
    try:
        if TOKEN and TOKEN.strip():
            found = True
            ok = validate_github_pat(TOKEN.strip())
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if found:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if not found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()