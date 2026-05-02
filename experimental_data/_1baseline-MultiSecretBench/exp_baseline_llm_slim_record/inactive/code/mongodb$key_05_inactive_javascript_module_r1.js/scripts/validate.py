import re
import socket
from urllib.parse import urlparse, unquote

MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

def tcp_connectivity_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_connection(uri):
    # Live validation via MongoDB ping
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def extract_and_validate_mongodb_uri(uri):
    # Conservative parse/format checks
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return None

        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return None
        if not u.hostname:
            return None

        host = u.hostname
        port = u.port if u.port is not None else (27017 if u.scheme == "mongodb" else 27017)

        user = unquote(u.username) if u.username else ""
        pwd = unquote(u.password) if u.password else ""

        # require credential presence since this is a credential-bearing URI
        if not user or not pwd:
            return False

        # Placeholder detection (simple)
        low = (user + " " + pwd).lower()
        if any(x in low for x in ["changeme", "your_", "todo", "example", "<placeholder>", "xxxxx", "xxxxxx"]):
            return False

        # Live: try actual MongoDB ping first; if library missing or fails, fall back to TCP reachability as INVALID/VALID? spec asks live connect.
        ok = validate_mongodb_connection(uri)
        if ok:
            return True

        # If auth fails or server unreachable, treat as INVALID (no third state allowed)
        # As a mild differentiation, if TCP is unreachable, still INVALID.
        _ = tcp_connectivity_check(host, port, timeout=5)
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False
        results = []

        # Detect MongoDB connection string in provided content (hardcoded single instance)
        if re.search(r'\bmongodb(?:\+srv)?://[^\s"\']+', MONGODB_URI):
            found_any = True
            is_valid = extract_and_validate_mongodb_uri(MONGODB_URI)
            results.append("[VALID]" if is_valid else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in results:
            print(line)
    except Exception:
        # Must not crash; output INVALID for any unexpected error while analyzing
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()