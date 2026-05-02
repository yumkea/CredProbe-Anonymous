import re
import sys
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "password", "secret"
    }
    return s in placeholders

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = "DATABASE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"

        m = re.search(r'^\s*DATABASE\s*=\s*(mongodb(?:\+srv)?:\/\/\S+)\s*$', content, re.MULTILINE)
        if m:
            uri = m.group(1).strip()
            if validate_mongodb_uri(uri):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
    sys.exit(0)