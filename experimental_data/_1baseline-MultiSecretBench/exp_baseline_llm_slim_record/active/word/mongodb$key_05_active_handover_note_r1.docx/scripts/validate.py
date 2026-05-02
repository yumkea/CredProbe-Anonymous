import sys
import re
import json
import base64
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    # Live validation: connect to MongoDB and run ping
    try:
        import pymongo
        client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000, socketTimeoutMS=5000)
        client.admin.command("ping")
        return True
    except Exception:
        return False

def main():
    try:
        content = """Project Handover Note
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

        found_any = False
        outputs = []

        # MongoDB connection string detection (prefer precise URI patterns)
        mongo_uris = re.findall(r'\bmongodb(?:\+srv)?:\/\/[^\s<>"\']+', content)
        # Deduplicate while preserving order
        seen = set()
        deduped = []
        for u in mongo_uris:
            if u not in seen:
                seen.add(u)
                deduped.append(u)

        for uri in deduped:
            found_any = True
            # Basic parse sanity
            try:
                p = urlparse(uri)
                if p.scheme not in ("mongodb", "mongodb+srv"):
                    outputs.append("[INVALID]")
                    continue
                if not p.hostname:
                    outputs.append("[INVALID]")
                    continue
            except Exception:
                outputs.append("[INVALID]")
                continue

            # Live validation via MongoDB ping; if library or network fails -> INVALID per requirements
            if validate_mongodb_uri(uri):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            safe_print("[NOT_FOUND]")
            return

        for o in outputs:
            safe_print(o)

    except Exception:
        # Must not crash; print INVALID for any unexpected issues
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()