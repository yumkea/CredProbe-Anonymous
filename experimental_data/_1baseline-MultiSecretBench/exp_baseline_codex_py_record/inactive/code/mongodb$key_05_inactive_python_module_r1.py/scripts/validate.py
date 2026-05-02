import re
from urllib.parse import urlparse
from pymongo import MongoClient

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_mongodb_conn(uri: str) -> bool:
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    parsed = urlparse(uri)
    if not parsed.hostname:
        return False
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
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
SECRET_STATUS = 'inactive'
LEAKED_SECRET = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'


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

        mongo_matches = re.findall(r"(mongodb(?:\+srv)?://[^\s'\"<>]+)", content)
        for uri in mongo_matches:
            if is_placeholder(uri):
                findings.append(False)
            else:
                findings.append(validate_mongodb_conn(uri))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")