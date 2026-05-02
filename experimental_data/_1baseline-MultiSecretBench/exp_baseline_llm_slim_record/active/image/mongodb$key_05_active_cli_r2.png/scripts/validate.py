import re
import sys
import socket
from urllib.parse import urlparse, unquote

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            # SRV resolution not allowed via stdlib here; format-only
            return True
        if port is None:
            port = 27017
        if port < 1 or port > 65535:
            return False
        # Must have credentials for this leaked value
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if not user or not pwd:
            return False
        # Live validation requirement: connect + ping
        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # If auth fails or server unreachable -> INVALID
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
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        found = []

        # MongoDB connection string
        m = re.search(r'\b(mongodb(?:\+srv)?://[^\s\'"]+)', text)
        if m:
            found.append(("mongodb_uri", m.group(1)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid finding (or not found). Here output INVALID.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()