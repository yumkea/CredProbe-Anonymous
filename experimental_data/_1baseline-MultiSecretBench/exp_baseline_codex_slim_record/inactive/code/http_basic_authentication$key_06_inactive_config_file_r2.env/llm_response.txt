import re
from urllib.parse import urlparse
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none", "password"
    }
    return s in placeholders or s.startswith("your_")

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
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        token = f"{p.username}:{p.password}".encode("utf-8")
        _ = base64.b64encode(token).decode("ascii")
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        findings = []

        if re.search(r"^https?://[^/\s:@]+:[^@\s/]+@[^/\s:]+(?::\d+)?", leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")