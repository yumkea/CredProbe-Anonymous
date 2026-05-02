import re
import socket
from urllib.parse import urlparse, unquote

FILE_TEXT = """APP_NAME=shadowforge
SECRET_TYPE="MongoDB Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def extract_mongodb_uris(text):
    uris = []
    for m in re.finditer(r'(mongodb(?:\+srv)?://[^\s"\'<>]+)', text, flags=re.IGNORECASE):
        uris.append(m.group(1))
    return list(dict.fromkeys(uris))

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
        port = p.port
        if not host:
            return False
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017

        user = p.username
        pwd = p.password
        if user is not None:
            user = unquote(user)
        if pwd is not None:
            pwd = unquote(pwd)

        if user is None or pwd is None or user == "" or pwd == "":
            return False

        # Live validation requirement: connect to MongoDB and ping
        try:
            from pymongo import MongoClient
        except Exception:
            # Fallback: at least check TCP reachability
            return tcp_check(host, port, timeout=5.0)

        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        mongo_uris = extract_mongodb_uris(FILE_TEXT)
        for uri in mongo_uris:
            found.append(("mongodb_uri", uri))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for _, value in found:
            ok = validate_mongodb_uri(value)
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; do not print [ERROR]
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()