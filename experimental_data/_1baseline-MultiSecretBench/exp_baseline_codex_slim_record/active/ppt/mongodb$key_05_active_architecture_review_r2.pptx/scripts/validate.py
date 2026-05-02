import re
from urllib.parse import urlparse, parse_qs
from pymongo import MongoClient

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_mongodb(conn_str):
    if not conn_str.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        parsed = urlparse(conn_str)
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        if is_placeholder(parsed.username) or is_placeholder(parsed.password):
            return False
        client = MongoClient(conn_str, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        pattern = r'mongodb(?:\+srv)?://[^\s\'"<>]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return

        for c in found:
            if validate_mongodb(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()