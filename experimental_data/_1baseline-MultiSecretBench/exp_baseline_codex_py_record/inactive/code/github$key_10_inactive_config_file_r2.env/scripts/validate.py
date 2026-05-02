import re
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    low = s.lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample", "null", "none"
    }
    return low in placeholders or s == ""

def validate_github_token(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"(ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|ghs_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]+)", token):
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

def main():
    findings = []

    file_text = """APP_NAME=shadowforge
SECRET_TYPE="GitHub Personal Access Token"
SECRET_STATUS="inactive"
LEAKED_SECRET="ghp_T30p6KMUiyP0PtW7ZGwrorKieq0D3139T6ma"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', file_text)
    if m:
        token = m.group(1).strip()
        if token.startswith(("ghp_", "gho_", "ghs_", "github_pat_")):
            findings.append(validate_github_token(token))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")