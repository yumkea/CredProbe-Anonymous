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
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if not host:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"
        found = []

        m = re.search(r'\bMONGO_URL\s*=\s*([^\s#]+)', content)
        if m:
            uri = m.group(1).strip()
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()