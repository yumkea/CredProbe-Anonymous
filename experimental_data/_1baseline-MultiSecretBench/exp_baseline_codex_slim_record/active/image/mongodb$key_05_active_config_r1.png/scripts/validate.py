import re
from urllib.parse import urlparse

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.scheme or not p.netloc:
            return False
        if "@" not in p.netloc:
            return False
        userinfo, hostinfo = p.netloc.rsplit("@", 1)
        if ":" not in userinfo:
            return False
        user, pwd = userinfo.split(":", 1)
        if not user or not pwd:
            return False
        if not hostinfo:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        matches = re.findall(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        results = []
        for v in matches:
            if validate_mongodb_uri(v):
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