import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy",
        "none", "null", "nil"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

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

def detect_items(text: str):
    findings = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        v = m.group(1).strip()
        if "://" in v and "@" in v:
            findings.append(("basic_auth_url", v))
    return findings

if __name__ == "__main__":
    try:
        file_content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="HTTP Basic Auth URL"
SECRET_STATUS="inactive"
LEAKED_SECRET="http://testuser:TestPass124!@219.223.206.186:11451"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        items = detect_items(file_content)
        if not items:
            print("[NOT_FOUND]")
        else:
            for typ, val in items:
                if typ == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")