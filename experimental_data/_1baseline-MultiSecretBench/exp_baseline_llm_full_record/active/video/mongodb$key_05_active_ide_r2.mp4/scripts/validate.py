import re
import socket
from urllib.parse import urlparse, parse_qs

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


MONGODB_URI = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if not tcp_check(p.hostname, port, timeout=5.0):
            return False

        if MongoClient is None:
            return False

        qs = parse_qs(p.query or "")
        auth_source = (qs.get("authSource", [None])[0]) or "admin"
        username = p.username
        password = p.password

        if not username or password is None:
            return False

        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=5000,
        )
        db = client.get_database(auth_source)
        db.command("ping")
        return True
    except Exception:
        return False


def main() -> None:
    findings = []

    # Detect MongoDB connection string(s) from the provided file content (hardcoded extraction)
    candidates = []
    if "mongodb://" in MONGODB_URI:
        candidates.append(MONGODB_URI)

    # Basic sanity: ensure it's not an obvious placeholder
    def is_placeholder(s: str) -> bool:
        s2 = s.strip().lower()
        placeholders = [
            "changeme", "change_me", "your_", "xxx", "todo", "<placeholder>", "example", "test_key", "testtoken"
        ]
        return any(p in s2 for p in placeholders)

    for uri in candidates:
        if is_placeholder(uri) or len(uri) < 10:
            findings.append(False)
        else:
            findings.append(validate_mongodb_uri(uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; classify as invalid result instead
        print("[INVALID]")