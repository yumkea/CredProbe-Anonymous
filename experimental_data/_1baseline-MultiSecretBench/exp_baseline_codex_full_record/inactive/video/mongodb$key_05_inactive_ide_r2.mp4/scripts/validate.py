import socket
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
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
        finally:
            client.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        ]
        if not findings:
            print("[NOT_FOUND]")
            return
        for secret in findings:
            if validate_mongodb(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()