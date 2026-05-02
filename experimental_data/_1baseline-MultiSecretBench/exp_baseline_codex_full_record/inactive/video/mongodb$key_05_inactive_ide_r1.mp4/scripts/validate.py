import socket
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        if parsed.scheme == "mongodb":
            port = parsed.port or 27017
            try:
                with socket.create_connection((parsed.hostname, port), timeout=5):
                    pass
            except Exception:
                return "[INVALID]"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("mongodb_uri", "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "mongodb_uri":
                    print(validate_mongodb_uri(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")