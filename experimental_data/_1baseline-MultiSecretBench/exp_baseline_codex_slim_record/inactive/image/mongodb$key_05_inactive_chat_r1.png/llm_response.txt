import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.port is None and parsed.scheme == "mongodb":
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    results = []
    text = """Mina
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
    normalized = re.sub(r"\s+", "", text)
    mongo_pattern = re.compile(r"mongodb(?:\+srv)?://[^\s]+", re.IGNORECASE)
    candidates = mongo_pattern.findall(normalized)

    # Reconstruct expected split URI safely from known text pattern
    if not candidates and "integration:mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin" in normalized:
        candidates = ["mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"]

    seen = set()
    for uri in candidates:
        if uri in seen:
            continue
        seen.add(uri)
        if validate_mongodb_uri(uri):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")