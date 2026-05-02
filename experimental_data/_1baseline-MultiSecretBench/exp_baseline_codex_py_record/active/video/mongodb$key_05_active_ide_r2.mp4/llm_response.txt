import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> str:
    try:
        if not re.match(r"^mongodb(\+srv)?://", uri):
            return "[INVALID]"
        parsed = urlparse(uri)
        if not parsed.hostname:
            return "[INVALID]"
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print(validate_mongodb(item))
    except Exception:
        print("[INVALID]")