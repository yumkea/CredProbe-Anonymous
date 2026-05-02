import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # Format check + TCP reachability (no auth attempt to avoid writes; ping would require pymongo and credentials)
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        # Must include credentials for this target
        if u.username is None or u.password is None:
            return False
        # TCP check
        return tcp_connect(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r'\bmongodb(?:\+srv)?://', leaked_secret):
        found.append(("mongodb_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")