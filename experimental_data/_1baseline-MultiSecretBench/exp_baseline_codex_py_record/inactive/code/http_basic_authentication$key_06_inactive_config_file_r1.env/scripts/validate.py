import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s == ""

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
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        if re.search(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^@\s]+@[^/\s]+", leaked_secret):
            results.append("[VALID]" if validate_basic_auth_url(leaked_secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()