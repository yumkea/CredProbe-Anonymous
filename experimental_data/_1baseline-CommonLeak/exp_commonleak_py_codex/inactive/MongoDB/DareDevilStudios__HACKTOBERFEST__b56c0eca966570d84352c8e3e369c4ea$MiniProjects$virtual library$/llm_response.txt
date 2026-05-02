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
    results = []
    try:
        content = "DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db\n"
        m = re.search(r'^\s*DATABASE\s*=\s*(mongodb(?:\+srv)?://\S+)\s*$', content, flags=re.MULTILINE)
        if m:
            results.append(validate_mongodb(m.group(1).strip()))
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if not results:
            print("[INVALID]")
        else:
            for _ in results:
                print("[INVALID]")