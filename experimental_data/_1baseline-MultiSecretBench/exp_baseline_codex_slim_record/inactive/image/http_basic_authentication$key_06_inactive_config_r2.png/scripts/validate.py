import re
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "none", "null"
    }
    if v in placeholders:
        return True
    if "your_" in v and "_here" in v:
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.username) < 1 or len(p.password) < 8:
            return False
        if p.port is None:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

        # Detect and validate Basic Auth URL (URL-embedded user:pass@host)
        if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+', leaked_secret):
            results.append("[VALID]" if validate_basic_auth_url(leaked_secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; print INVALID instead
        print("[INVALID]")

if __name__ == "__main__":
    main()