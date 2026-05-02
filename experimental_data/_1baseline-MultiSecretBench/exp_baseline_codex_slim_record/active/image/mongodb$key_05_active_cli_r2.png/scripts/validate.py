import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.scheme or not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        host = parsed.hostname
        port = parsed.port if parsed.port else (27017 if parsed.scheme == "mongodb" else 27017)
        s = socket.create_connection((host, port), timeout=5)
        s.close()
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

        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\']+', content)
        for m in mongo_matches:
            found.append(("mongodb", m.strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "mongodb":
                if validate_mongodb_uri(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()