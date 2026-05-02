import re
from urllib.parse import urlparse
import socket
import pymongo

def validate_mongodb_uri(uri):
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        host = parsed.hostname
        port = parsed.port or (27017 if uri.startswith("mongodb://") else 27017)
        try:
            s = socket.create_connection((host, port), timeout=5)
            s.close()
        except Exception:
            return False
        try:
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            client.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        mongo_matches = re.findall(r'mongodb(?:\+srv)?:\/\/[^\s\'"]+', text)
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