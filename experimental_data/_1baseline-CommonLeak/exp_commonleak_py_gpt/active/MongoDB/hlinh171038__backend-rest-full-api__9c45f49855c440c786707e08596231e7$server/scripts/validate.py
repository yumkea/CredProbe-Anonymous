import re
import sys
from urllib.parse import urlparse
import socket

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000), socketTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_generic_secret_value(val: str) -> bool:
    v = (val or "").strip()
    if len(v) < 8:
        return False
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key", "yourkey", "your-api-key", "your_api_key", "your token",
        "yourtoken", "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if any(p in low for p in placeholders):
        return False
    if re.fullmatch(r"[xX\*_\-\.]{8,}", v):
        return False
    return True

def main():
    results = []

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"

    # Validate MongoDB connection string (live)
    try:
        ok = validate_mongodb_uri(mongodb_uri, timeout=5.0)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    # Also validate embedded user/pass as generic secrets (format/placeholder check)
    try:
        p = urlparse(mongodb_uri)
        user = p.username or ""
        pwd = p.password or ""
        if user:
            results.append("[VALID]" if validate_generic_secret_value(user) else "[INVALID]")
        if pwd:
            results.append("[VALID]" if validate_generic_secret_value(pwd) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            sys.stdout.write(r + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)