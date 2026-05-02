import re
from urllib.parse import urlparse, parse_qs
import pymongo

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def validate_mongodb_conn(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if is_placeholder(uri):
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def find_targets(text: str):
    found = []
    mongo_pattern = r'mongodb(?:\+srv)?:\/\/[^\s"\']+'
    for m in re.finditer(mongo_pattern, text, flags=re.IGNORECASE):
        found.append(("mongodb", m.group(0)))
    return found

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
    try:
        targets = find_targets(text)
        if not targets:
            print("[NOT_FOUND]")
            return
        for ttype, value in targets:
            if ttype == "mongodb":
                print("[VALID]" if validate_mongodb_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()