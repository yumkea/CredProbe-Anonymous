import socket
from urllib.parse import urlparse
try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if MongoClient is None:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    findings.append(validate_mongodb_uri(mongodb_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")