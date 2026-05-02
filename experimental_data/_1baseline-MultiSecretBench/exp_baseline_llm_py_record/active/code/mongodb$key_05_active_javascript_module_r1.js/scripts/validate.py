import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        from pymongo import MongoClient
    except Exception:
        return False

    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False

        # Basic sanity: must have host
        if not p.netloc:
            return False

        # Avoid accidentally logging secrets; do not print.
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        # Ping admin DB
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    # Embedded extracted secret from provided file content
    secrets = [
        ("mongodb_uri", "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"),
    ]

    found_any = False
    for stype, val in secrets:
        if stype == "mongodb_uri":
            found_any = True
            ok = validate_mongodb_uri(val)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not output [ERROR]; ensure exit code 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)