import re
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if u.scheme == "mongodb+srv":
            # SRV uses DNS; do not attempt here without dnspython; format-only minimal check
            return True
        if port is None:
            port = 27017
        # Live validation: TCP reachability (minimal "usable" signal without pymongo due to possible missing server/API)
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: MongoDB Connection String
Status Label: active
Exact Credential: mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        findings = []
        # MongoDB connection string detection (conservative)
        m = re.search(r'\b(mongodb(?:\+srv)?://[^\s"\'<>]+)', text)
        if m:
            findings.append(("mongodb_uri", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            ok = False
            if kind == "mongodb_uri":
                ok = validate_mongodb(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for the single expected finding
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()