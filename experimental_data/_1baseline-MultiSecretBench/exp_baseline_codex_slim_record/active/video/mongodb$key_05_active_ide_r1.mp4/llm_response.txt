import re
from urllib.parse import urlparse
from pymongo import MongoClient

def validate_mongodb_uri(uri: str) -> bool:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb" and not parsed.port:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

def detect_secrets():
    text = """
LEAKED_SECRET = 'mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin'
"""
    findings = []
    mongo_pattern = r"mongodb(?:\+srv)?://[^\s'\"`]+"
    matches = re.findall(mongo_pattern, text)
    for m in matches:
        findings.append(("mongodb", m))
    return findings

if __name__ == "__main__":
    try:
        findings = detect_secrets()
        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "mongodb":
                    print("[VALID]" if validate_mongodb_uri(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")