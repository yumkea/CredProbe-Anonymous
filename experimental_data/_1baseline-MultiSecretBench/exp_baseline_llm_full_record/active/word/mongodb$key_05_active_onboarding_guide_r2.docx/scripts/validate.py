import re
import sys
from urllib.parse import urlparse, unquote

def validate_mongodb_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        import pymongo
    except Exception:
        return False

    try:
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=int(timeout * 1000), connectTimeoutMS=int(timeout * 1000))
        client.admin.command("ping")
        return True
    except Exception:
        return False

def extract_mongodb_uri(text: str):
    m = re.search(r'\bmongodb(?:\+srv)?:\/\/[^\s<>"\'\]]+', text)
    return m.group(0) if m else None

def main():
    text = """Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    uri = extract_mongodb_uri(text)
    if not uri:
        print("[NOT_FOUND]")
        return

    # Basic sanity parse to avoid false positives
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv") or not u.hostname:
            print("[INVALID]")
            return
        if u.username is None or u.password is None:
            print("[INVALID]")
            return
        _ = unquote(u.username)
        _ = unquote(u.password)
    except Exception:
        print("[INVALID]")
        return

    try:
        ok = validate_mongodb_uri(uri, timeout=5.0)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)