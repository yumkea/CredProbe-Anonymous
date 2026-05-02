import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not p.hostname or not p.username or not p.password:
            return "[INVALID]"
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\nPORT = 5010\n"
        findings = []

        m = re.search(r'MONGO_URL\s*=\s*(\S+)', content)
        if m:
            findings.append(validate_mongodb(m.group(1).strip()))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()