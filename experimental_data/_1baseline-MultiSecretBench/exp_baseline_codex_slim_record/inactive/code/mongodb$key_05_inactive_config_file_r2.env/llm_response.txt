import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and (p.port is not None) and not (1 <= p.port <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        return True
    except Exception:
        return False

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

if __name__ == "__main__":
    results = []
    try:
        leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

        found_any = False

        if leaked_secret:
            found_any = True
            if is_placeholder(leaked_secret):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_mongodb_uri(leaked_secret) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")