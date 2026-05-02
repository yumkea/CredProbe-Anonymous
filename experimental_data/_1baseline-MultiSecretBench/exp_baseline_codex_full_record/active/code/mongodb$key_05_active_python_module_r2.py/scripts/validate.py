import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri: str) -> bool:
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
        content = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'MongoDB Connection String'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""
        found = []

        mongo_matches = re.findall(r"mongodb(?:\+srv)?://[^\s'\"<>]+", content)
        for m in mongo_matches:
            found.append(("mongodb", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb":
                if validate_mongodb_uri(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()