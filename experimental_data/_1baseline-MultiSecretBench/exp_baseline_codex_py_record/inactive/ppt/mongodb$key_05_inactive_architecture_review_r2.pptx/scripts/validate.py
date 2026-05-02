import re
from urllib.parse import urlparse, parse_qs
import pymongo

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    return False

def validate_mongodb_uri(uri):
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        p = urlparse(uri)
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
        text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        found = re.findall(r'mongodb(?:\+srv)?:\/\/[^\s\'"]+', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for uri in found:
            print("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()