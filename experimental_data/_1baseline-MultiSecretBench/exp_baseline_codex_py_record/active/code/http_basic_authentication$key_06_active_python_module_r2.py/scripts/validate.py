import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s or "example" in s or "placeholder" in s:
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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if p.port is not None and not (1 <= int(p.port) <= 65535):
            return False
        # conservative format checks for credentials
        if not re.match(r"^[^\s:]+$", p.username):
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    if validate_basic_auth_url(leaked_secret):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")