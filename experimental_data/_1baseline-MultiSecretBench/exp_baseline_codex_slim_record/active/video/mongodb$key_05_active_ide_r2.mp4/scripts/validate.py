import re
from urllib.parse import urlparse
from pymongo import MongoClient

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_")

def validate_mongodb_uri(uri: str) -> bool:
    if not isinstance(uri, str) or not uri:
        return False
    if is_placeholder(uri):
        return False
    if not re.match(r"^mongodb(\+srv)?://", uri):
        return False
    p = urlparse(uri)
    if not p.hostname:
        return False
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = [
        ("mongodb_conn", "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin")
    ]
    try:
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mongodb_conn":
                    print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")