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
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        for m in mongo_matches:
            found.append(("mongodb", m.strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mongodb":
                print("[VALID]" if validate_mongodb_uri(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()