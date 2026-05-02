import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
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
        m = re.search(r'LEAKED_SECRET_VALUE=(mongodb(?:\+srv)?://[^\s]+)', text)
        if not m:
            print("[NOT_FOUND]")
            return
        uri = m.group(1).strip()
        if validate_mongodb_uri(uri):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()