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
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host or not user or pwd is None:
            return False
        if len(user) < 1 or len(pwd) < 1:
            return False
        if not tcp_check(host, port, timeout=5.0):
            return False
        return True
    except Exception:
        return False

def extract_secrets(text):
    found = []

    m = re.search(r"\b(mongodb\+srv://[^\s'\"`<>]+|mongodb://[^\s'\"`<>]+)\b", text, re.IGNORECASE)
    if m:
        found.append(("mongodb_uri", m.group(1)))

    return found

def main():
    try:
        file_text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=MongoDB Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
LOG_LEVEL=info
"""
        secrets = extract_secrets(file_text)

        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, val in secrets:
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; still print something per found/overall.
        print("[INVALID]")

if __name__ == "__main__":
    main()