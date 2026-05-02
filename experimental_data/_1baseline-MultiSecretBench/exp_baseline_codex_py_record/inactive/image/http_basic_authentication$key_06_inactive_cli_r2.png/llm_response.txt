import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$"""

    m = re.search(r"LEAKED_SECRET_VALUE=(\S+)", text)
    if m:
        leaked = m.group(1).strip()
        findings.append(("[VALID]" if validate_basic_auth_url(leaked) else "[INVALID]"))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for f in findings:
            print(f)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")