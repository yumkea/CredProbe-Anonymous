import re
import base64
import json
from urllib.parse import urlparse, unquote
import socket

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        import pymongo
        from pymongo.errors import PyMongoError
    except Exception:
        # Can't truly validate without library; do strict parse + reachability
        try:
            u = urlparse(uri)
            if u.scheme not in ("mongodb", "mongodb+srv"):
                return False
            if not u.hostname or not u.port:
                return False
            if not tcp_check(u.hostname, u.port, timeout=5):
                return False
            return True
        except Exception:
            return False

    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded content values
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(\+srv)?://", mongodb_uri):
        found_any = True
        try:
            ok = validate_mongodb_uri(mongodb_uri)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")
        return

    for o in outputs:
        safe_print(o)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead
        safe_print("[INVALID]")