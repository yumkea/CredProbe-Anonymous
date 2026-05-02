import re
import sys
from urllib.parse import urlparse, parse_qs
import pymongo

def validate_mongodb_uri(uri):
    try:
        if not re.match(r"^mongodb(\+srv)?://", uri):
            return False
        parsed = urlparse(uri)
        if not parsed.hostname:
            return False
        if parsed.username is None or parsed.password is None:
            return False
        timeout_ms = 5000
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=timeout_ms, connectTimeoutMS=timeout_ms, socketTimeoutMS=timeout_ms)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: inactive
Exact Credential: mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        m = re.findall(r"mongodb(?:\+srv)?://[^\s\"'<>]+", text)
        for uri in m:
            findings.append(("mongodb", uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "mongodb":
                print("[VALID]" if validate_mongodb_uri(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()