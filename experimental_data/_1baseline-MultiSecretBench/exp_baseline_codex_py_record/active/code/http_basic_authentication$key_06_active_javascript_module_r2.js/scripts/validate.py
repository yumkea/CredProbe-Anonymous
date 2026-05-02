import re
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample", "null", "none"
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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        found_labels = []

        leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

        if re.search(r"^https?://[^/\s:@]+:[^@\s]+@[^/\s:]+(?::\d+)?(?:/.*)?$", leaked_secret):
            found_labels.append("[VALID]" if validate_basic_auth_url(leaked_secret) else "[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for label in found_labels:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()