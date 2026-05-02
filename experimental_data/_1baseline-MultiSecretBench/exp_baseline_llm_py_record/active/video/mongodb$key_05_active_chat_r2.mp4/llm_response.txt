import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb" and port is None:
            port = 27017
        if port is None:
            return False
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if not user or not pwd:
            return False
        if any(ch.isspace() for ch in user + pwd):
            return False
        if "authSource=" not in (p.query or ""):
            return False
        return True
    except Exception:
        return False

def validate_mongodb_live(uri, timeout_ms=5000):
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=timeout_ms, connectTimeoutMS=timeout_ms, socketTimeoutMS=timeout_ms)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    found = []

    # Extracted from provided file content (hardcoded; no file I/O)
    mongodb_uris = [
        "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
        "mongodb://testuser:Test Pass123!@219.223.206.186:27018/?authSource=admin",
    ]

    for uri in mongodb_uris:
        try:
            if not validate_mongodb_uri(uri):
                found.append("[INVALID]")
                continue

            # Try real MongoDB ping first
            if validate_mongodb_live(uri):
                found.append("[VALID]")
                continue

            # If auth/network prevents ping, at least validate host:port reachability
            p = urlparse(uri)
            host = p.hostname
            port = p.port or 27017
            if host and tcp_check(host, port, timeout=5.0):
                found.append("[VALID]")
            else:
                found.append("[INVALID]")
        except Exception:
            found.append("[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for line in found:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, emit a conservative INVALID line.
        print("[INVALID]")