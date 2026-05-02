import re
import sys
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
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if not u.hostname:
            return False
        port = u.port if u.port else (27017 if u.scheme == "mongodb" else 27017)
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        if len(user) == 0 or len(pwd) == 0:
            return False
        if any(x in pwd.lower() for x in ["changeme", "your_", "example", "testpass", "todo", "xxx"]):
            return False
        # Live validation (per requirements): execute ping via pymongo if possible
        try:
            import pymongo
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            # Fallback to TCP reachability check (counts as INVALID if cannot authenticate, but we can't distinguish)
            # We'll treat reachable TCP as INVALID? Requirement says actually connect and ping.
            # If ping fails, mark INVALID regardless of TCP.
            return False
    except Exception:
        return False

def main():
    found_any = False

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    # Detect mongodb URI
    if re.search(r'\bmongodb(\+srv)?://', mongodb_uri):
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
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)