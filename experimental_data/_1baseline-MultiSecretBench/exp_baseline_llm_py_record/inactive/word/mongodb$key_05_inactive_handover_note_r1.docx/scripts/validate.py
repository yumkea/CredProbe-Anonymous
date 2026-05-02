import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme != "mongodb":
            return False
        if not p.hostname or not p.port:
            return False
        if p.port <= 0 or p.port > 65535:
            return False
        # Live validation per constraints: do TCP reachability check
        return tcp_check(p.hostname, p.port, timeout=5)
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

        # MongoDB connection string
        m = re.search(r'Exact Credential:\s*(mongodb://[^\s]+)', text)
        if m:
            found.append(("mongodb_uri", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_conn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; output INVALID on any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()