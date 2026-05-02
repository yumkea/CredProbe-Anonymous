import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False

        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False

        # For mongodb+srv, port is typically resolved via SRV; we won't do DNS SRV here.
        if u.scheme == "mongodb+srv":
            return True

        port = u.port or 27017

        # Live validation: TCP reachability (auth requires pymongo; dataset may not be accessible)
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    labels = []

    text = """Project Handover Note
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

    # Extract MongoDB connection strings
    mongo_candidates = []
    for m in re.finditer(r'\bmongodb(?:\+srv)?:\/\/[^\s"\']+', text):
        mongo_candidates.append(m.group(0).strip().rstrip(").,;"))

    # De-duplicate while preserving order
    seen = set()
    mongo_uris = []
    for c in mongo_candidates:
        if c not in seen:
            seen.add(c)
            mongo_uris.append(c)

    for uri in mongo_uris:
        try:
            if validate_mongodb_uri(uri):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        except Exception:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens
        # If there were no detections, still follow NOT_FOUND behavior.
        print("[INVALID]")