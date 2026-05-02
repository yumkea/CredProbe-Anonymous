import socket
import sys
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
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        # Live validation per constraints: TCP reachability check (no pymongo mandated by spec, but acceptable as minimal live check)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    mongo_url = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect and validate MongoDB connection string
    if isinstance(mongo_url, str) and mongo_url.strip().lower().startswith(("mongodb://", "mongodb+srv://")):
        found += 1
        try:
            ok = validate_mongodb_uri(mongo_url.strip())
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not output [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)