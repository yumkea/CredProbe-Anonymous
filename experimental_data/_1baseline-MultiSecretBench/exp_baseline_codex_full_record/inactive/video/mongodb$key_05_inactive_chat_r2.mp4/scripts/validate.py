import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return "[INVALID]"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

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

Leave it for the screenshot set and then rotate it."""
        uris = list(dict.fromkeys(re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)))
        if not uris:
            print("[NOT_FOUND]")
            return
        for uri in uris:
            print(validate_mongodb(uri))
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()