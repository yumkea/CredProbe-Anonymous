import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_conn_string(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    outputs = []
    try:
        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        if mongodb_uri:
            outputs.append("[VALID]" if validate_mongodb_conn_string(mongodb_uri) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")