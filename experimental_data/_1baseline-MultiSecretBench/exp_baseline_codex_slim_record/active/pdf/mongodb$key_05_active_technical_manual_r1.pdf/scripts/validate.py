import re
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb_uri(uri):
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        if parsed.scheme == "mongodb" and not parsed.port:
            return False
        try:
            client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
            client.admin.command("ping")
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    results = []
    try:
        content = """Service Configuration Manual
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
        mongo_uris = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', content)
        for uri in mongo_uris:
            results.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()