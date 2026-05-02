import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port
            if port is None:
                # default port is allowed
                port = 27017
            if not (1 <= int(port) <= 65535):
                return False
        # Must have credentials for this specific finding
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if not user or not pwd:
            return False
        # Basic sanity: authSource/params parsing not required; just ensure it isn't obviously malformed
        return True
    except Exception:
        return False

def try_mongo_ping(uri: str, timeout_s: float = 5.0) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=int(timeout_s * 1000), connectTimeoutMS=int(timeout_s * 1000))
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

def main():
    outputs = []

    # Extracted from file content
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"

    # Validate presence/format then live validate via ping
    if validate_mongodb_uri(mongodb_uri):
        if try_mongo_ping(mongodb_uri, timeout_s=5.0):
            outputs.append("[VALID]")
        else:
            outputs.append("[INVALID]")
    else:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on unexpected error, mark invalid and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)