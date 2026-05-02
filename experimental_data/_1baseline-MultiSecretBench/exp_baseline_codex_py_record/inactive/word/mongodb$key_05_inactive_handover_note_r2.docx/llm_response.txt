import re
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb_uri(uri: str) -> bool:
    try:
        if not uri.startswith(("mongodb://", "mongodb+srv://")):
            return False
        parsed = urlparse(uri)
        if not parsed.netloc:
            return False
        if "@" not in parsed.netloc:
            return False
        # Live validation via pymongo ping
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        mongo_pattern = re.compile(r'mongodb(?:\+srv)?:\/\/[^\s\'"<>]+', re.IGNORECASE)
        found = mongo_pattern.findall(text)

        if not found:
            print("[NOT_FOUND]")
        else:
            for uri in found:
                if validate_mongodb_uri(uri):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")