import re
import socket
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    # Prefer live validation: attempt MongoDB ping if pymongo available; otherwise TCP connectivity check.
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        # Fallback: TCP connect to host:port from the URI
        try:
            p = urlparse(uri)
            host = p.hostname
            port = p.port or 27017
            if not host:
                return False
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except Exception:
            return False

def main():
    found = []

    leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if isinstance(leaked_secret, str) and leaked_secret.startswith(("mongodb://", "mongodb+srv://")):
        found.append(("mongodb_uri", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()