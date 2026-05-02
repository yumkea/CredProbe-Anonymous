import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
    if m:
        secret = m.group(1).strip()
        if validate_mongodb_uri(secret):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")