import re
import requests

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_github_token(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", token):
        return False
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for tok in findings:
                print("[VALID]" if validate_github_token(tok) else "[INVALID]")
    except Exception:
        print("[INVALID]")