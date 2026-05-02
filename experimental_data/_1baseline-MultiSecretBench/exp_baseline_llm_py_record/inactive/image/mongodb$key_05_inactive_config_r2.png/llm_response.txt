import re
import socket
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if u.username is None or u.password is None:
            return False
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found_any = False

    leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    if isinstance(leaked_secret, str) and leaked_secret.startswith(("mongodb://", "mongodb+srv://")):
        found_any = True
        ok = validate_mongodb_uri(leaked_secret, timeout=5.0)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")