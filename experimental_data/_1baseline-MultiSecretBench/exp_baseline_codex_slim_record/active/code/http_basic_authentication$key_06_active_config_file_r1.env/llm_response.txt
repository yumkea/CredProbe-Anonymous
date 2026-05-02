import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "sample", "dummy", "null", "none", "undefined", "password"
    }
    return s in placeholders or s.startswith("your_") or "placeholder" in s

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    outputs = []
    try:
        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
        if validate_basic_auth_url(leaked_secret):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")