import re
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
            # SRV implies DNS-based; do a minimal format validation only
            return True
        if port is None:
            port = 27017
        # Live validation: TCP reachability only (no auth attempt required by spec)
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    found_any = False

    leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect and validate MongoDB connection string(s)
    mongodb_candidates = []
    if isinstance(leaked_secret, str) and leaked_secret.startswith(("mongodb://", "mongodb+srv://")):
        mongodb_candidates.append(leaked_secret)

    for uri in mongodb_candidates:
        found_any = True
        ok = validate_mongodb_uri(uri)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")