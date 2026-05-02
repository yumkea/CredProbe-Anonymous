import re
from urllib.parse import urlparse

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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []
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
        m = re.search(r'LEAKED_SECRET="([^"]+)"', text)
        if m:
            findings.append(("mongodb", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, value in findings:
            if typ == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()