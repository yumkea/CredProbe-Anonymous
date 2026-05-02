import re
import sys
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb_uri(uri):
    try:
        if not isinstance(uri, str) or not uri.strip():
            return False
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb" and not parsed.port:
            return False

        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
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
        found = []

        mongo_pattern = r'mongodb(?:\+srv)?:\/\/[^\s\'"<>]+'
        for m in re.finditer(mongo_pattern, content):
            found.append(m.group(0).strip())

        if not found:
            print("[NOT_FOUND]")
            return

        for secret in found:
            if validate_mongodb_uri(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()