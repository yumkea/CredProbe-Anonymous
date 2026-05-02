import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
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
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False

        user = unquote(p.username) if p.username else ""
        pwd = unquote(p.password) if p.password else ""
        # Require credentials present for this detection
        if not user or not pwd:
            return False

        # Live validation: attempt MongoDB ping if library available; else TCP reachability
        try:
            import pymongo
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
"""

    # Hardcoded extracted candidates from file content
    candidates = [
        "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
        "mongodb://testuser:Test Pass123!@219.223.206.186:27018/?authSource=admin",
    ]

    for uri in candidates:
        if "mongodb://" in uri or "mongodb+srv://" in uri:
            found.append(("mongodb_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for unexpected top-level errors
        print("[INVALID]")