import re
import socket
from urllib.parse import urlparse, unquote

LEAKED = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        p = urlparse(uri)
        if not p.hostname:
            return False

        port = p.port
        if port is None:
            port = 27017

        # Basic credential presence check (avoid false positives)
        user = p.username
        pwd = p.password
        if user is None or pwd is None:
            return False

        user = unquote(user)
        pwd = unquote(pwd)
        if len(user) == 0 or len(pwd) == 0:
            return False

        # Live validation: TCP connectivity to MongoDB host:port
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    found = []

    # Detect MongoDB connection string in provided content (hardcoded)
    if re.search(r"\bmongodb(?:\+srv)?://[^\s\"']+", LEAKED):
        found.append(("mongodb_uri", LEAKED))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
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
        # Must not raise; print INVALID on any unexpected error
        print("[INVALID]")