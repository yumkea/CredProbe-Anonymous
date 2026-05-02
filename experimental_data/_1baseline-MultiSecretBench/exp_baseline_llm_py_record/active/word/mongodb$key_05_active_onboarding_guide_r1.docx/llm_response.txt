import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        if p.username is None or p.password is None:
            return False

        if p.scheme == "mongodb":
            port = int(p.port)
            if port <= 0 or port > 65535:
                return False
            if not tcp_connect(p.hostname, port, timeout=5):
                return False
            return True

        # mongodb+srv: DNS SRV resolution would be needed; format check only
        return True
    except Exception:
        return False

def main():
    findings = []

    mongo_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    findings.append(("mongodb_uri", mongo_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")