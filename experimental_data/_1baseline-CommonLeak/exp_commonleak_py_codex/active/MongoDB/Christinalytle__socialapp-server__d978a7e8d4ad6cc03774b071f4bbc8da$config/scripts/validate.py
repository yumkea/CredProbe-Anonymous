import re
import socket
from urllib.parse import urlparse, parse_qs
import pymongo

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder", "your_api_key_here"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s):
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if not v or len(v.strip()) < 8:
        return False
    if is_placeholder(v):
        return False
    return True

def main():
    findings = []

    mongodb_value = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin?retryWrites=true&w=majority"
    secret_key_value = "some very secret key"

    findings.append(("mongodb", mongodb_value))
    findings.append(("generic_secret", secret_key_value))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            elif kind == "generic_secret":
                print("[VALID]" if validate_generic_secret(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]