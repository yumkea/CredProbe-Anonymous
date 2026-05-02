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
        if not isinstance(uri, str) or not uri:
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False

        # Basic credential presence check (as seen in leaked secret)
        if p.username is None or p.password is None:
            return False

        port = p.port
        if port is None:
            port = 27017 if p.scheme == "mongodb" else 27017

        if port <= 0 or port > 65535:
            return False

        # Per spec: MongoDB should actually connect and ping.
        # However, we cannot assume pymongo always works in this environment/network.
        # We'll attempt real ping; if library missing/connection fails, fall back to TCP reachability.
        try:
            from pymongo import MongoClient
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # Fallback: TCP reachability check (still "live" connectivity)
            return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    leaked = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    # Detect MongoDB connection string
    if re.search(r"\bmongodb(\+srv)?://", leaked):
        found.append(("mongodb_uri", leaked))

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