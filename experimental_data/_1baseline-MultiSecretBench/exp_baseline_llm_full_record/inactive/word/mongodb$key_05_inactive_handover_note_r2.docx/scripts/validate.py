import re
import sys
from urllib.parse import urlparse

def validate_mongodb_uri(uri: str) -> bool:
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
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

        found = []

        # MongoDB connection string(s)
        for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s<>"\']+', text):
            uri = m.group(0).strip().rstrip(').,;')
            found.append(("mongodb_uri", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "mongodb_uri":
                # Basic parse sanity (avoid obvious false positives)
                try:
                    u = urlparse(value)
                    if u.scheme not in ("mongodb", "mongodb+srv") or not u.hostname:
                        print("[INVALID]")
                        continue
                except Exception:
                    print("[INVALID]")
                    continue

                ok = validate_mongodb_uri(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not raise; print INVALID for any unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()