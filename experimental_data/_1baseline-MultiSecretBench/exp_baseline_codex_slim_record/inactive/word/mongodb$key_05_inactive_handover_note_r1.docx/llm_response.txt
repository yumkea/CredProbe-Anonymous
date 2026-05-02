import re
import sys
from urllib.parse import urlparse
try:
    from pymongo import MongoClient
except Exception:
    MongoClient = None

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        if p.scheme == "mongodb" and not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if MongoClient is None:
            return False
        client = MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def extract_secrets(text):
    findings = []
    mongo_pattern = re.compile(r'mongodb(?:\+srv)?:\/\/[^\s\'"<>]+', re.IGNORECASE)
    for m in mongo_pattern.finditer(text):
        findings.append(("mongodb", m.group(0)))
    return findings

def main():
    file_content = """Project Handover Note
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
    results_printed = 0
    try:
        findings = extract_secrets(file_content)
        if not findings:
            print("[NOT_FOUND]")
            return
        for kind, value in findings:
            if kind == "mongodb":
                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
                results_printed += 1
        if results_printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)