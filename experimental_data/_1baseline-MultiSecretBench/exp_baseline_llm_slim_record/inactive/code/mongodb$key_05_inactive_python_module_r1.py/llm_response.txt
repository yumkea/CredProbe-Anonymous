import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not isinstance(uri, str) or not uri:
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 27017 if p.scheme == "mongodb" else 27017
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if not tcp_check(p.hostname, port, timeout=5):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    if mongodb_uri:
        found_any = True
        try:
            ok = validate_mongodb_uri(mongodb_uri)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass