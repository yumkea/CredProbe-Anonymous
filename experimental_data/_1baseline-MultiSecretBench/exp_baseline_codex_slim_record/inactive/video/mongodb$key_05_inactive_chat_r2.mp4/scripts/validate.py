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
        client.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
I just pulled the deployment notes for this environment.

Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
Please confirm this MongoDB Connection String matches the runbook exactly: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        uris = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        seen = set()
        found_any = False
        for uri in uris:
            if uri in seen:
                continue
            seen.add(uri)
            found_any = True
            if validate_mongodb(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()