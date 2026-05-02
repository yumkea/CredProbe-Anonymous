import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        port = parsed.port if parsed.port else (27017 if parsed.scheme == "mongodb" else None)
        if parsed.scheme == "mongodb" and (port is None or port <= 0 or port > 65535):
            return "[INVALID]"
        if parsed.username is None or parsed.password is None:
            return "[INVALID]"
        if len(parsed.username) == 0 or len(parsed.password) == 0:
            return "[INVALID]"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can
verify the integration: mongodb://testuser:TestPass1
24!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    normalized = content.replace("\n", "")
    pattern = re.compile(r'mongodb(?:\+srv)?://[^\s\'"<>]+', re.IGNORECASE)
    matches = pattern.findall(normalized)

    if not matches:
        print("[NOT_FOUND]")
        return

    for m in matches:
        print(validate_mongodb_uri(m))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")