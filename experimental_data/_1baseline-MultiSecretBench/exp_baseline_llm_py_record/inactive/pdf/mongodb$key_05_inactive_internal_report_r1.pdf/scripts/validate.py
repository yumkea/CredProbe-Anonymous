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
        p = urlparse(uri)
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if uri.startswith("mongodb://") else 27017)
        if port <= 0 or port > 65535:
            return False
        if not p.username or p.password is None:
            return False
        if len(p.password) < 1:
            return False
        # Live validation (network reachability only per allowed methods guidance for non-local env)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    # Embedded extracted credential from provided file content (no file I/O)
    text = """Internal Incident Review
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

    outputs = []

    try:
        # Detect MongoDB connection strings
        mongo_candidates = re.findall(r'\bmongodb(?:\+srv)?://[^\s<>"\'\)\]]+', text)
        # De-duplicate while preserving order
        seen = set()
        mongo_uris = []
        for u in mongo_candidates:
            if u not in seen:
                seen.add(u)
                mongo_uris.append(u)

        for uri in mongo_uris:
            try:
                outputs.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; pipeline will label [ERROR] otherwise
        print("[INVALID]")

if __name__ == "__main__":
    main()