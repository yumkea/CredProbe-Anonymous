import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme or not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"

        m = re.search(r'^\s*MONGO_URL\s*=\s*(\S+)\s*$', content, re.MULTILINE)
        if m:
            mongo_url = m.group(1).strip()
            if validate_mongodb_uri(mongo_url):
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
    main()