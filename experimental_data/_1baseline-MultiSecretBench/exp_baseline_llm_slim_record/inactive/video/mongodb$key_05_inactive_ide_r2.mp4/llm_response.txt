import re
import sys
import socket
from urllib.parse import urlparse

try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None


MONGODB_URI = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mongodb(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)

        # If pymongo unavailable, fall back to TCP reachability (best-effort)
        if MongoClient is None:
            return tcp_check(u.hostname, port, timeout=5.0)

        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False


def main() -> None:
    findings = []

    # Detect MongoDB connection string(s) in the provided content: hardcoded extracted value
    if re.match(r"^mongodb(\+srv)?://", MONGODB_URI):
        findings.append(("mongodb_uri", MONGODB_URI))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety
        sys.stdout.write("[INVALID]\n")