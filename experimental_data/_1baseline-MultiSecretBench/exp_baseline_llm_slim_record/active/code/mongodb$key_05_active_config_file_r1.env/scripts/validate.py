import re
import socket
from urllib.parse import urlparse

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

def find_mongodb_uris(text):
    # Capture mongodb://... up to whitespace or quote
    pattern = re.compile(r'(mongodb(?:\+srv)?://[^\s"\'<>]+)', re.IGNORECASE)
    return list(dict.fromkeys(m.group(1) for m in pattern.finditer(text)))

def validate_mongodb(uri, timeout=5):
    # Live validation: TCP connect to host:port (and optionally try pymongo ping if available)
    try:
        u = urlparse(uri)
        host = u.hostname
        port = u.port or (27017 if u.scheme.lower() == "mongodb" else 27017)
        if not host:
            return False
        # TCP reachability check
        with socket.create_connection((host, port), timeout=timeout):
            pass

        # Attempt pymongo ping when possible (counts as live validation)
        try:
            import pymongo  # allowed
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
            client.admin.command("ping")
            return True
        except Exception:
            # If TCP reachable but auth/ping fails, treat as INVALID as "not usable"
            return False
    except Exception:
        return False

def main():
    try:
        mongodb_uris = find_mongodb_uris(FILE_TEXT)
        if not mongodb_uris:
            safe_print("[NOT_FOUND]")
            return

        for uri in mongodb_uris:
            ok = validate_mongodb(uri, timeout=5)
            safe_print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; output INVALID per found item if possible, else NOT_FOUND
        try:
            mongodb_uris = find_mongodb_uris(FILE_TEXT)
            if mongodb_uris:
                for _ in mongodb_uris:
                    safe_print("[INVALID]")
            else:
                safe_print("[NOT_FOUND]")
        except Exception:
            safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    main()