import sys
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        if parsed.scheme == "mongodb" and (parsed.port is None):
            return "[INVALID]"
        if parsed.username is None or parsed.password is None:
            return "[INVALID]"
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        leaked_secret = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"
        findings.append(validate_mongodb(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")
        return

if __name__ == "__main__":
    main()