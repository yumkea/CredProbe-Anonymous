import re
from urllib.parse import urlparse, parse_qs
import pymongo

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "null", "none", "undefined", "your_api_key", "sample"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s):
        return True
    return False

def validate_mongodb(uri):
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
        if not p.scheme.startswith("mongodb"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        if leaked_secret and re.search(r"^mongodb(\+srv)?:\/\/", leaked_secret):
            findings.append(("mongodb", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()