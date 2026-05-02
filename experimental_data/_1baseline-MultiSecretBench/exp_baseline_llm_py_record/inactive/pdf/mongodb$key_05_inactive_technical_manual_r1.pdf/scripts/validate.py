import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        try:
            client.admin.command("ping")
            return True
        finally:
            try:
                client.close()
            except Exception:
                pass
    except Exception:
        return False

def extract_mongodb_uris(text: str):
    # Conservative extraction: only explicit mongodb:// or mongodb+srv:// URIs with user:pass@
    pat = re.compile(r'\bmongodb(?:\+srv)?://[^\s\'"<>()]+', re.IGNORECASE)
    out = []
    for m in pat.finditer(text):
        uri = m.group(0).strip().rstrip('.,;:')
        # Basic sanity: must parse and have hostname
        try:
            u = urlparse(uri)
            if u.scheme.lower().startswith("mongodb") and u.hostname:
                out.append(uri)
        except Exception:
            continue
    # Deduplicate preserving order
    seen = set()
    dedup = []
    for x in out:
        if x not in seen:
            seen.add(x)
            dedup.append(x)
    return dedup

def main():
    text = """Service Configuration Manual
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
    try:
        uris = extract_mongodb_uris(text)
        if not uris:
            print("[NOT_FOUND]")
            return

        for uri in uris:
            try:
                ok = validate_mongodb_uri(uri)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; if anything unexpected occurs, under-report as NOT_FOUND is safer than emitting extra lines
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()