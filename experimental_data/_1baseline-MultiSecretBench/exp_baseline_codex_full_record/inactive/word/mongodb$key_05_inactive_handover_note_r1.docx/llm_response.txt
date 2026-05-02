import re
from urllib.parse import urlparse
import pymongo

def validate_mongodb_uri(uri: str) -> str:
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("mongodb", "mongodb+srv"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        if parsed.scheme == "mongodb" and parsed.port is None:
            return "[INVALID]"
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        client.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []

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

        mongo_matches = re.findall(r'mongodb(?:\+srv)?://[^\s\'"]+', text)
        for m in mongo_matches:
            findings.append(validate_mongodb_uri(m))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")