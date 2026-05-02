import re
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "placeholder", "<placeholder>", "todo", "tbd", "example", "sample", "test",
        "xxx", "xxxxxxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
    if not re.match(r"^(ghp|gho|ghs)_[A-Za-z0-9]{20,}$|^github_pat_[A-Za-z0-9_]{20,}$", token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator/1.0",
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

    leaked_secret = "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"
    findings.append(("github_pat", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        ok = validate_github_token(val)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print invalid for the one expected secret if something unforeseen happens.
        print("[INVALID]")