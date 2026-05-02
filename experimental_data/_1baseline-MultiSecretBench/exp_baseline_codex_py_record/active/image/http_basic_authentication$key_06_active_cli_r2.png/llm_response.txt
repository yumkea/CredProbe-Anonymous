import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 1:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=http://testuser:TestPass123!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$"""

    m = re.search(r'LEAKED_SECRET_VALUE\s*=\s*(\S+)', text)
    if m:
        url = m.group(1).strip()
        findings.append(("[VALID]" if validate_basic_auth_url(url) else "[INVALID]"))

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