import socket
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb":
            port = parsed.port or 27017
            s = socket.create_connection((parsed.hostname, port), timeout=5)
            s.close()
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for secret in findings:
                if validate_mongodb_uri(secret):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")