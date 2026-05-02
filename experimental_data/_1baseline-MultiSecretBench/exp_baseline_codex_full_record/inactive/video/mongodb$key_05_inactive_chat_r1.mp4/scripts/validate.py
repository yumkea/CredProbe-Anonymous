import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname or not parsed.port:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, socketTimeoutMS=5000, connectTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass1 24!@219.223.206.186:27018/?authSource=admin
Posting the MongoDB Connection String here so we can verify the integration: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
"""
        found = []

        # Detect full MongoDB URI
        mongo_full = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        for m in mongo_full:
            if "@" in m and re.search(r':\d+/?', m):
                found.append(m)

        # Reconstruct split URI pattern seen in text
        split_match = re.search(
            r'(mongodb://[^\s\'"]+)\s+([^\s\'"]*@[0-9]{1,3}(?:\.[0-9]{1,3}){3}:\d+/\?authSource=[A-Za-z0-9_]+)',
            content
        )
        if split_match:
            reconstructed = split_match.group(1) + split_match.group(2)
            found.append(reconstructed)

        # Deduplicate
        uniq = []
        for x in found:
            if x not in uniq:
                uniq.append(x)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for uri in uniq:
            if validate_mongodb(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()