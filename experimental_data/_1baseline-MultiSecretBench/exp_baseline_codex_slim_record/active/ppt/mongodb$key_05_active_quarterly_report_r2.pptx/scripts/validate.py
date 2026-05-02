import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb":
            if parsed.port is None:
                return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def detect_items(text: str):
    items = []
    mongo_pattern = re.compile(r'mongodb(?:\+srv)?://[^\s\'"<>]+', re.IGNORECASE)
    for m in mongo_pattern.finditer(text):
        items.append(("mongodb", m.group(0)))
    return items

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = detect_items(content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for kind, value in found:
                if kind == "mongodb":
                    print("[VALID]" if validate_mongodb(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")