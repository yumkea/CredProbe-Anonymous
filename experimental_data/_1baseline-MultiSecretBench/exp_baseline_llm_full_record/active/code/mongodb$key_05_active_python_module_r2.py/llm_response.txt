import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        try:
            client.close()
        except Exception:
            pass
        return False

def main():
    found_any = False

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
    if mongodb_uri and mongodb_uri.startswith("mongodb"):
        found_any = True
        # Basic sanity parse to reduce false positives
        try:
            p = urlparse(mongodb_uri)
            if p.scheme not in ("mongodb", "mongodb+srv") or not p.hostname or p.port is None:
                print("[INVALID]")
            else:
                print("[VALID]" if validate_mongodb_uri(mongodb_uri) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected errors
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)