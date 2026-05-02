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

if __name__ == "__main__":
    try:
        findings = []
        text = "Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        m = re.search(r'(mongodb(?:\+srv)?://[^\s]+)', text)
        if m:
            findings.append(("mongodb", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "mongodb":
                    print(validate_mongodb(v))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")