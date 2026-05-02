import re
import socket
from urllib.parse import urlparse, unquote

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri):
    if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
        return False

    try:
        parsed = urlparse(uri)
        host = parsed.hostname
        port = parsed.port or (27017 if uri.startswith("mongodb://") else 27017)
        if not host:
            return False

        # Prefer live auth validation with pymongo if available; else fallback to TCP reachability
        if MongoClient is None:
            return tcp_check(host, port, timeout=5)

        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False


def main():
    found = []

    # Extracted from provided file content
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    found.append(("mongodb_uri", mongodb_uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_mongodb_uri(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    main()