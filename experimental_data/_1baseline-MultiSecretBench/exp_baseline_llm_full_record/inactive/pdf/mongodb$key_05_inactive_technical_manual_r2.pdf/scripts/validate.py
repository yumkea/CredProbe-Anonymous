import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        from pymongo import MongoClient
    except Exception:
        return False

    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port if parsed.port is not None else (27017 if parsed.scheme == "mongodb" else 27017)

        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=int(timeout * 1000),
            connectTimeoutMS=int(timeout * 1000),
            socketTimeoutMS=int(timeout * 1000),
            retryWrites=False,
        )
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    # Embedded extracted credential from provided file content (no file I/O).
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

    findings = []
    if "mongodb://" in mongodb_uri or "mongodb+srv://" in mongodb_uri:
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in findings:
        try:
            ok = validate_mongodb_uri(val, timeout=5.0)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline treats non-zero exit as [ERROR]
        sys.stdout.write("[INVALID]\n")