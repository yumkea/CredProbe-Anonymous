import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        port = u.port
        if not host:
            return False
        if u.scheme == "mongodb+srv":
            # SRV lookup not available without DNS; do minimal format validation
            return True
        if port is None:
            port = 27017
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_secrets(text):
    found = []
    # MongoDB connection string
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s\'"]+', text):
        found.append(("mongodb_uri", m.group(0).rstrip(";,") ))
    return found

def main():
    content = "MONGO_URL = mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"
    items = extract_secrets(content)

    if not items:
        print("[NOT_FOUND]")
        return

    for kind, val in items:
        ok = False
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if anything unexpected happens.
        print("[INVALID]")