import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme or not p.hostname:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = '''APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
'''
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            found.append(m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for secret in found:
            if validate_mongodb_uri(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()