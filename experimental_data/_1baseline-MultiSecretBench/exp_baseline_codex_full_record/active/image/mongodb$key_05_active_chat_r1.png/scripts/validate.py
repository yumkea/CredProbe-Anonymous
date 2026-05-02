import re
import socket
from urllib.parse import urlparse
import pymongo

def validate_mongodb(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can
verify the integration: mongodb://testuser:TestPass1
23!@219.223.206.186:27018/?authSource=admin
Mina
M
I see it. Marking this sample as active for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        m = re.search(r'(mongodb(?:\+srv)?://[^\s]+)', content, re.IGNORECASE)
        if m:
            uri = m.group(1)
            if validate_mongodb(uri):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()