import re
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        host = p.hostname
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        except Exception:
            return False
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        for m in mongo_matches:
            found.append(("mongodb", m))

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "mongodb":
                    ok = validate_mongodb_uri(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")