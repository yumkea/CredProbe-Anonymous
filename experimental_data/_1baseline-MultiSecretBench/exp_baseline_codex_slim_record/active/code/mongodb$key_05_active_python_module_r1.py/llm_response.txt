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

if __name__ == "__main__":
    try:
        findings = []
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
        mongodb_matches = re.findall(r"mongodb(?:\+srv)?://[^\s'\"<>]+", content)
        for m in mongodb_matches:
            findings.append(("mongodb", m))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "mongodb":
                    print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")