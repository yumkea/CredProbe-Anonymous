import re
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key",
        "your_api_key", "todo", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace", "changeme", "todo", "placeholder", "example"]):
        return True
    return False

def validate_github_token(token: str) -> str:
    if is_placeholder(token) or len(token) < 20:
        return "[INVALID]"
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,}", token) and not re.fullmatch(r"github_pat_[A-Za-z0-9_]{20,}", token):
        return "[INVALID]"
    try:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "internal-audit-validator"
        }
        r = requests.get("https://api.github.com/user", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    if re.match(r"^gh[ops]_[A-Za-z0-9]{20,}$", leaked_secret) or leaked_secret.startswith("github_pat_"):
        findings.append(("github_token", leaked_secret))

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
        print("[INVALID]")