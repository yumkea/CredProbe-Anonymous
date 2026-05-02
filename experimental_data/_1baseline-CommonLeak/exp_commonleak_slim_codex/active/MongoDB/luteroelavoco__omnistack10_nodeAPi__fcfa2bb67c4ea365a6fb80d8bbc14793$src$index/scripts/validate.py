import socket
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.port is not None and (parsed.port <= 0 or parsed.port > 65535):
            return False
        if parsed.username is None or parsed.password is None:
            return False
    except Exception:
        return False

    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    findings = []

    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    findings.append(validate_mongodb_uri(mongodb_uri))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")