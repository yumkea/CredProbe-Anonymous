import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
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

def main():
    try:
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            found.append(("mongodb_uri", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mongodb_uri":
                print("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()