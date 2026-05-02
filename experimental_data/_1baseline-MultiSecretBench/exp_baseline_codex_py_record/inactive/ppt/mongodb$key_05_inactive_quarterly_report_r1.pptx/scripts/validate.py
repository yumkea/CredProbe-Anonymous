import re
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb(uri):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def detect_secrets(text):
    findings = []
    mongo_pattern = re.compile(r'mongodb(?:\+srv)?://[^\s\'"]+')
    for m in mongo_pattern.finditer(text):
        findings.append(("mongodb", m.group(0)))
    return findings

if __name__ == "__main__":
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        findings = detect_secrets(content)
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "mongodb":
                    print("[VALID]" if validate_mongodb(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")