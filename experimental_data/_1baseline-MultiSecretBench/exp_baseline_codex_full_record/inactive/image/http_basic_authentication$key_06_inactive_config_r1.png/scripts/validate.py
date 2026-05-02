import re
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example",
        "test", "password", "secret", "token", "api_key", "apikey", "null", "none"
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="HTTP Basic Auth URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="http://testuser:TestPass124!@219.223.206.186:11451"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            findings.append(("basic_auth_url", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()