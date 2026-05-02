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
            return True
        except Exception:
            return False
        finally:
            s.close()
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
        findings = []
        m = re.search(r'LEAKED_SECRET_VALUE=(mongodb(?:\+srv)?://\S+)', content)
        if m:
            findings.append(("mongodb", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mongodb":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()