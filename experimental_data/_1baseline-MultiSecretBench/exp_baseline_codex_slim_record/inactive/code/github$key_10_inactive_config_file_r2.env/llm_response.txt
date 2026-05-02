import re
import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "placeholder", "dummy", "sample"
    }
    return v in placeholders or v.startswith("your_") or v.endswith("_here")

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.match(r'^(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,255})$', token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_and_validate():
    content = """APP_NAME=shadowforge
SECRET_TYPE="GitHub Personal Access Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    results = []

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        token = m.group(1).strip()
        if token:
            results.append(validate_github_token(token))

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        detect_and_validate()
    except Exception:
        print("[INVALID]")