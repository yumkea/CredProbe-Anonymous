import re
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if not p.username or not p.password:
            return False
        if p.scheme == "mongodb" and p.port is None:
            return False
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        pattern = r'mongodb(?:\+srv)?:\/\/[^\s"\'<>]+'
        found = re.findall(pattern, content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for uri in found:
                print("[VALID]" if validate_mongodb(uri) else "[INVALID]")
    except Exception:
        print("[INVALID]")