import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        if not (1 <= int(port) <= 65535):
            return False
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if not user or not pwd:
            return False
        if len(pwd) < 3:
            return False
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        m = re.search(r"LEAKED_SECRET_VALUE\s*=\s*(mongodb(?:\+srv)?://[^\s]+)", text)
        if m:
            found.append(("mongodb_uri", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()