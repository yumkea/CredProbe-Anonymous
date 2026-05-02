import re
import socket
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        # live validation
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if not value or len(value.strip()) < 8:
            return False
        placeholders = {
            "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "dummy", "sample"
        }
        v = value.strip().lower()
        if v in placeholders or "your_" in v or "placeholder" in v:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
        findings.append(("mongodb", mongodb_uri))

        # Also validate embedded password as generic secret
        findings.append(("generic_secret", "TestPass123!"))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            elif ftype == "generic_secret":
                print("[VALID]" if validate_generic_secret(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; emit INVALID instead
        print("[INVALID]")

if __name__ == "__main__":
    main()