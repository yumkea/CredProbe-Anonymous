import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", ""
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
        user = p.username
        pwd = p.password
        if len(user) == 0 or len(pwd) == 0:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(user) < 1 or len(pwd) < 8:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content_values = {
            "LEAKED_SECRET": "http://testuser:TestPass123!@219.223.206.186:11451"
        }

        findings = []

        leaked = content_values.get("LEAKED_SECRET", "")
        if leaked and re.match(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+(?::\d+)?(?:/.*)?$", leaked):
            findings.append(("basic_auth_url", leaked))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")