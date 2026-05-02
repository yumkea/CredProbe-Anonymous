import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        user = p.username
        pwd = p.password
        if not host:
            return False
        if user is None or pwd is None:
            return False
        u = unquote(user)
        pw = unquote(pwd)
        if not u or not pw:
            return False
        if len(pw) < 3:
            return False
        return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
    m = re.search(r"LEAKED_SECRET_VALUE=(mongodb(?:\+srv)?://\S+)", content)
    if m:
        found.append(m.group(1))

    if not found:
        print("[NOT_FOUND]")
        return

    for uri in found:
        try:
            ok = validate_mongodb_uri(uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)