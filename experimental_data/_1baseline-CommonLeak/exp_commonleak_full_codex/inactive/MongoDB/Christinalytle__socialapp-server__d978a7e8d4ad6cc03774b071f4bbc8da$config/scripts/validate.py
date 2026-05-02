import re
from urllib.parse import urlparse
import socket

def validate_mongodb(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(v):
    v2 = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "null", "none"
    }
    if v2 in placeholders:
        return True
    if "your_" in v2 and "_here" in v2:
        return True
    return False

def validate_generic_secret(v):
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

if __name__ == "__main__":
    results = []

    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key = "some very secret key"

    # MongoDB credential validation (reachable host/port as live check fallback)
    results.append("[VALID]" if validate_mongodb(mongodb_uri) else "[INVALID]")

    # Generic secret validation
    results.append("[VALID]" if validate_generic_secret(secret_key) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(r)
            else:
                print("[INVALID]")