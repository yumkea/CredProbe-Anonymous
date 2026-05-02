import re
from urllib.parse import urlparse
import pymongo

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_mongodb_uri(uri: str) -> str:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return "[INVALID]"
        p = urlparse(uri)
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        try:
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        candidates = [
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        ]
        seen = set()
        for c in candidates:
            if c not in seen:
                seen.add(c)
                results.append(validate_mongodb_uri(c))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")