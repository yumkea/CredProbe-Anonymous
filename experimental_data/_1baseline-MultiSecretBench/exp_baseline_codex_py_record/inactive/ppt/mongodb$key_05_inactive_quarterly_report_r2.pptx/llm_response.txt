import re
import socket
from urllib.parse import urlparse
import pymongo

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder", "none", "null"
    }
    return s in placeholders

def validate_mongodb(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb":
            port = p.port or 27017
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
        client = pymongo.MongoClient(conn_str, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s"\']+', content)
        for m in mongo_matches:
            if is_placeholder(m):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_mongodb(m) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()