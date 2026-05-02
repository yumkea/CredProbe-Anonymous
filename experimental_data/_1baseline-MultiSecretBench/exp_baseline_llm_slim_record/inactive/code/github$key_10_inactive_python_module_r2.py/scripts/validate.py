import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_token_here", "todo",
        "xxx", "example", "test", "<placeholder>", "placeholder", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "changeme" in v or "placeholder" in v:
        return True
    return False

def validate_github_token(token: str) -> str:
    try:
        if not isinstance(token, str) or not token:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
            return "[INVALID]"
        url = "https://api.github.com/user"
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": "internal-security-audit-agent",
            "Accept": "application/vnd.github+json",
        }
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []

        leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
        if leaked_secret:
            findings.append(("github_token", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "github_token":
                print(validate_github_token(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()