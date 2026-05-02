import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        if not parsed.username or not parsed.password:
            return False
        if parsed.scheme == "mongodb":
            port = parsed.port if parsed.port else 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((parsed.hostname, port))
            except Exception:
                return False
            finally:
                s.close()
        return True
    except Exception:
        return False

def main():
    results = []
    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
    mongodb_matches = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
    for uri in mongodb_matches:
        is_valid = validate_mongodb_uri(uri)
        results.append("[VALID]" if is_valid else "[INVALID]")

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