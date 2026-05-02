import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
...
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
...
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin
"""
        mongo_candidates = set(re.findall(r'mongodb(?:\+srv)?://[^\s\'"<>`]+', content))
        validated_any = False

        for cand in mongo_candidates:
            # exclude clearly broken split version with space won't be captured; this handles compact forms
            if "@" in cand and re.search(r':\d+/?', cand):
                validated_any = True
                if validate_mongodb(cand):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")

        if not validated_any:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()