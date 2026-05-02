import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test", "null", "none"
    }
    return p in placeholders or p.startswith("your_")

def validate_basic_auth_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        if len(parsed.username.strip()) == 0 or len(parsed.password.strip()) == 0:
            return False
        if is_placeholder(parsed.username) or is_placeholder(parsed.password):
            return False
        return True
    except Exception:
        return False

def main():
    try:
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

        findings = []

        m = re.search(r'LEAKED_SECRET_VALUE\s*=\s*(\S+)', text)
        if m:
            val = m.group(1).strip()
            findings.append(("basic_auth_url", val))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()