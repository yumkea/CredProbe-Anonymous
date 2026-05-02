import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        from pymongo import MongoClient
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found_any = False
        printed = 0

        # MongoDB connection string detection
        mongo_uris = set(re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text))
        for uri in mongo_uris:
            found_any = True
            ok = False
            try:
                p = urlparse(uri)
                if p.scheme.startswith("mongodb") and p.hostname and p.port:
                    ok = validate_mongodb_uri(uri)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            printed += 1

        if not found_any or printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()