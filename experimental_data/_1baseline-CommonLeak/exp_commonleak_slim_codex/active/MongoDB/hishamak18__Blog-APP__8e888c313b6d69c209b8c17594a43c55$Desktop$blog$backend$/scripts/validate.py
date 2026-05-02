import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        return True
    except Exception:
        return False

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "password", "secret"
    }
    return s in placeholders

def main():
    results = []
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"

        m = re.search(r'^\s*MONGO_URL\s*=\s*(\S+)\s*$', content, re.MULTILINE)
        if m:
            mongo_uri = m.group(1).strip()
            if is_placeholder(mongo_uri):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_mongodb_uri(mongo_uri) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()