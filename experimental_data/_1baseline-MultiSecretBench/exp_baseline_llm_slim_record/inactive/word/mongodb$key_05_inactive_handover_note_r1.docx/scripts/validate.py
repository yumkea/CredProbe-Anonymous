import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (27017 if p.scheme == "mongodb" else 27017)
        if not p.username or p.password is None:
            return False
        # Live validation (no credentials sent): check TCP reachability to the host:port
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    labels = []

    content = """Project Handover Note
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

    try:
        # Extract MongoDB connection string(s)
        mongo_uris = re.findall(r'\bmongodb(?:\+srv)?://[^\s\'"<>()]+', content)
        # Deduplicate while preserving order
        seen = set()
        deduped = []
        for u in mongo_uris:
            if u not in seen:
                seen.add(u)
                deduped.append(u)

        for uri in deduped:
            ok = False
            try:
                ok = validate_mongodb_uri(uri)
            except Exception:
                ok = False
            labels.append("[VALID]" if ok else "[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for l in labels:
                print(l)
    except Exception:
        # Must not crash; if something unexpected happens and no labels emitted, emit INVALID once.
        try:
            if not labels:
                print("[INVALID]")
            else:
                for l in labels:
                    print(l)
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()