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
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        found = []
        text = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"

        mongo_pattern = re.compile(r"mongodb(?:\+srv)?://[^\s'\"<>]+")
        for m in mongo_pattern.finditer(text):
            found.append(("mongodb", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "mongodb":
                print("[VALID]" if validate_mongodb(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()