import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> bool:
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = "MONGO_URL = mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin\nPORT = 5010"
        m = re.search(r'MONGO_URL\s*=\s*(mongodb(?:\+srv)?://\S+)', content)
        if m:
            uri = m.group(1).strip()
            parsed = urlparse(uri)
            if parsed.scheme.startswith("mongodb") and parsed.hostname:
                results.append("[VALID]" if validate_mongodb(uri) else "[INVALID]")
            else:
                results.append("[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()