import re
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = str(v).strip().lower()
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", "none", ""}
    return s in placeholders

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        if not p.netloc:
            return False
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    if value is None:
        return False
    s = str(value).strip()
    if len(s) < 1:
        return False
    if is_placeholder(s):
        return False
    return True

if __name__ == "__main__":
    results = []
    try:
        uris = [
            "mongodb://alice:foo@%2Ftmp%2Fmongodb-27017.sock/admin",
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin",
            "mongodb://bob:bar@%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin?w=1"
        ]
        secrets = ["foo", "TestPass124!", "bar"]

        for u in uris:
            results.append("[VALID]" if validate_mongodb_uri(u) else "[INVALID]")

        for s in secrets:
            results.append("[VALID]" if validate_generic_secret(s) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")