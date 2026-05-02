import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "placeholder", "dummy", "sample", "none", "null"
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
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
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
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            secret = m.group(1)
            findings.append(("basic_auth_url", secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for typ, val in findings:
                if typ == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")