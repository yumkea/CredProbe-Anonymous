import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    if value is None:
        return False
    v = str(value).strip()
    if len(v) < 1:
        return False
    placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "null", "none"}
    if v.lower() in placeholders:
        return False
    return len(v) >= 3

if __name__ == "__main__":
    findings = []

    mongo_uris = [
        "mongodb://alice:foo@%2Ftmp%2Fmongodb-27017.sock/admin",
        "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
        "mongodb://bob:bar@%2Ftmp%2Fmongodb-27017.sock,%2Ftmp%2Fmongodb-27018.sock/admin?w=1",
    ]
    creds = [
        "foo",
        "bar",
        "TestPass123!",
    ]

    for uri in mongo_uris:
        findings.append(validate_mongodb_uri(uri))

    for c in creds:
        findings.append(validate_generic_secret(c))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")