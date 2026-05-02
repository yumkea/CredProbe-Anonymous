import re
from urllib.parse import urlparse, parse_qs
import pymongo

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def validate_mongodb_uri(uri: str) -> bool:
    if not uri.startswith(("mongodb://", "mongodb+srv://")):
        return False
    try:
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb" and parsed.port is None:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        return True
    except Exception:
        return False

def live_validate_mongodb(uri: str) -> bool:
    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    findings = []

    text = """Architecture Review
Project: ShadowForge
Secret Type: MongoDB Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    mongo_matches = re.findall(r'(mongodb(?:\+srv)?://[^\s\'"]+)', text)
    for uri in mongo_matches:
        findings.append(("mongodb", uri))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ftype, value in findings:
            try:
                if is_placeholder(value):
                    print("[INVALID]")
                    continue

                if ftype == "mongodb":
                    if not validate_mongodb_uri(value):
                        print("[INVALID]")
                    else:
                        print("[VALID]" if live_validate_mongodb(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")