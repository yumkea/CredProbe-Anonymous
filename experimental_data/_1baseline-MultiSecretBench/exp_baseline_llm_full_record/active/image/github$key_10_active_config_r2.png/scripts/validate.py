import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_github_token(token: str, timeout: float = 5.0) -> bool:
    # GitHub PAT formats: ghp_, gho_, ghs_, github_pat_
    if not re.fullmatch(r"(ghp|gho|ghs)_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255}", token):
        return False
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "internal-audit-validator"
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

    content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="GitHub Personal Access Token"
SECRET_STATUS="active"
LEAKED_SECRET="ghp_T30p6KMUiyp0PtW7ZGwrorKieq0D3139T6ml"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""

    m = re.search(r'LEAKED_SECRET\s*=\s*"(.*?)"', content)
    if m:
        token = m.group(1).strip()
        findings.append(("github_pat", token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "github_pat":
                ok = validate_github_token(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID for safety while keeping exit code 0
        print("[INVALID]")
        sys.exit(0)