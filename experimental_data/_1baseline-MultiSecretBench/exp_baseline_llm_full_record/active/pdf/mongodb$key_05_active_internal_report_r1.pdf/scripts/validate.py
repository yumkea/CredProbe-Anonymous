import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str) -> bool:
    try:
        import pymongo
        from pymongo.errors import OperationFailure, ServerSelectionTimeoutError, ConfigurationError, InvalidURI
    except Exception:
        return False

    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        try:
            client.close()
        except Exception:
            pass
        return True
    except Exception as e:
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
appearing in isolation.
"""
        found = []

        # MongoDB connection string extraction
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"<>]+', content):
            uri = m.group(0).rstrip('.,);:]\'"')
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        printed = 0
        for typ, val in found:
            if typ == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
                printed += 1

        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)