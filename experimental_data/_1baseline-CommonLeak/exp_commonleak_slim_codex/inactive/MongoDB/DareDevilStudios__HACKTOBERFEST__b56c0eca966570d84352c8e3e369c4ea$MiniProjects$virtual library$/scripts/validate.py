import re
from urllib.parse import urlparse, parse_qs
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb":
            port = parsed.port or 27017
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            client.close()
            return True
        else:
            client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            client.close()
            return True
    except Exception:
        return False

def main():
    try:
        found_any = False
        content = "DATABASE=mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin\n# DATABASE=mongodb://localhost/librain_db"
        pattern = re.compile(r'(?<!#\s*)(mongodb(?:\+srv)?://[^\s\'"]+)', re.IGNORECASE)
        matches = []
        for line in content.splitlines():
            if line.strip().startswith("#"):
                continue
            for m in re.finditer(r'(mongodb(?:\+srv)?://[^\s\'"]+)', line, re.IGNORECASE):
                matches.append(m.group(1))

        if not matches:
            print("[NOT_FOUND]")
            return

        for uri in matches:
            found_any = True
            if validate_mongodb_uri(uri):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()