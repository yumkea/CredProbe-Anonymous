import socket
import sys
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
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        if not tcp_check(u.hostname, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def main():
    labels = []

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    try:
        if validate_mongodb_uri(mongodb_uri):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat unexpected failure as invalid for a single finding if any, else not found.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)