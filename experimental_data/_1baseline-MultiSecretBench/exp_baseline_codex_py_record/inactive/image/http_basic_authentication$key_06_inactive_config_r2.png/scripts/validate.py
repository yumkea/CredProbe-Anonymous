import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "password"
    }
    return s in placeholders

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
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        if p.port is not None and not (1 <= p.port <= 65535):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

        if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+(?::\d{1,5})?$", leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")