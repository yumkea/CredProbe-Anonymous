import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def find_mongodb_uris(text: str):
    pattern = r"mongodb(?:\+srv)?://[^\s'\"<>]+"
    return re.findall(pattern, text)

if __name__ == "__main__":
    file_content = """import logging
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
    try:
        uris = find_mongodb_uris(file_content)
        if not uris:
            print("[NOT_FOUND]")
        else:
            for u in uris:
                print(validate_mongodb(u))
    except Exception:
        print("[INVALID]")