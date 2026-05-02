import re
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "placeholder", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_github_token(token):
    if not re.match(r'^(ghp_|gho_|ghs_|github_pat_)[A-Za-z0-9_]{20,}$', token or ""):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        leaked_secret = "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"
        findings = [("github_token", leaked_secret)]
        if not findings:
            print("[NOT_FOUND]")
            return
        for kind, value in findings:
            if kind == "github_token":
                print("[VALID]" if validate_github_token(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()