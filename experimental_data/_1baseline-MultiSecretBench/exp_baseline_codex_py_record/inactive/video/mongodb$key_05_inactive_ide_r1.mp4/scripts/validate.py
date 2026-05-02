import socket
from urllib.parse import urlparse
from pymongo import MongoClient
from pymongo.errors import PyMongoError

def validate_mongodb_uri(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        if parsed.scheme == "mongodb":
            port = parsed.port or 27017
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            try:
                s.connect((parsed.hostname, port))
            finally:
                s.close()
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return "[VALID]"
        except PyMongoError:
            return "[INVALID]"
        finally:
            client.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print(validate_mongodb_uri(item))
    except Exception:
        print("[INVALID]")