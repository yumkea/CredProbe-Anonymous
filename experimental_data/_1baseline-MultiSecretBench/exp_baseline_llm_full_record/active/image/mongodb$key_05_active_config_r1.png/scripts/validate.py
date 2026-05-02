import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        host = p.hostname
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not host:
            return False
        user = p.username
        pwd = p.password
        if user is None or pwd is None:
            return False
        if not user or not pwd:
            return False
        if p.scheme == "mongodb+srv":
            return True
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(?:\+srv)?://", leaked_secret):
        found.append(("mongodb_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()