import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    return s in placeholders or s == ""

def validate_github_token(token):
    if not re.fullmatch(r'(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)', token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "sec-audit-validator"
            },
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"

    if re.search(r'\b(ghp_|gho_|ghs_|github_pat_)\S+', leaked_secret):
        findings.append(("github_token", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        if kind == "github_token":
            print("[VALID]" if validate_github_token(value) else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")