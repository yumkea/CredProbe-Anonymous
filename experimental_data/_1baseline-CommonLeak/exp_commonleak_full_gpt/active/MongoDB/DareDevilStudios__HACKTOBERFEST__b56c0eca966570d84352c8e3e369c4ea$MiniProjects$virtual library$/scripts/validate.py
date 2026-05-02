import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """DATABASE=mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
# DATABASE=mongodb://localhost/librain_db
"""

MONGO_URI = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # First, parse and ensure it contains auth + host
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        # If userinfo is present, ensure non-empty
        if (u.username is not None or u.password is not None) and (not u.username or not u.password):
            return False
        return True
    except Exception:
        return False

def validate_mongodb_live(uri):
    # Prefer real ping if pymongo available; otherwise fall back to TCP reachability.
    try:
        if not validate_mongodb_uri(uri):
            return False

        u = urlparse(uri)
        host = u.hostname
        port = u.port or 27017

        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # If we can't authenticate or connect, treat as invalid; but ensure we at least tried reachability.
            return False if not tcp_check(host, port, timeout=5.0) else False
    except Exception:
        return False

def extract_secrets(text):
    found = []
    # MongoDB connection string (non-comment)
    for m in re.finditer(r'(?m)^\s*(?!#)\s*DATABASE\s*=\s*(mongodb(?:\+srv)?://[^\s#]+)\s*$', text):
        found.append(("mongodb_uri", m.group(1)))
    return found

def main():
    try:
        items = extract_secrets(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return

        for kind, val in items:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_live(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; exit 0 and print INVALID
        print("[INVALID]")

if __name__ == "__main__":
    main()