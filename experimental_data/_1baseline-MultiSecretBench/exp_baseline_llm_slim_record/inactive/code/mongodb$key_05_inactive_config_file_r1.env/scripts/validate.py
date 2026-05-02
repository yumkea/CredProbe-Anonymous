import socket
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not uri or not isinstance(uri, str):
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False

        host = p.hostname
        port = p.port
        user = p.username
        pwd = p.password

        if not host:
            return False

        if p.scheme == "mongodb":
            if port is None:
                port = 27017
            if port <= 0 or port > 65535:
                return False
            # "Live" validation per guidance: TCP connectivity check
            return tcp_check(host, port, timeout=5)

        # mongodb+srv: cannot reliably resolve/validate without DNS SRV; treat as format-only
        # But in our file it's mongodb://
        return False
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(?:\+srv)?://", leaked_secret):
        found.append(("mongodb_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")