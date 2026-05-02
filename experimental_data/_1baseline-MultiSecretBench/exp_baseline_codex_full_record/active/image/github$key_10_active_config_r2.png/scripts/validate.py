import re
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    low = s.lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample", "null", "none", ""
    }
    return low in placeholders

def validate_github_token(token):
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})", token):
        return False
    if is_placeholder(token):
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

def main():
    results = []
    leaked_secret = "ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"

    # Detect and validate GitHub token
    if leaked_secret and re.search(r"\b(ghp_|gho_|ghs_|github_pat_)", leaked_secret):
        results.append("[VALID]" if validate_github_token(leaked_secret) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")