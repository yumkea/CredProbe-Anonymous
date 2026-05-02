import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if not (1 <= int(port) <= 65535):
            return False

        # Live-ish validation per requirements: connect via TCP reachability check
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = r"""Internal Incident Review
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

        found = []

        # MongoDB connection strings
        for m in re.finditer(r'\b(mongodb(?:\+srv)?://[^\s"\'<>]+)', text, flags=re.IGNORECASE):
            uri = m.group(1).strip().rstrip(').,;')
            found.append(("mongodb_uri", uri))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "mongodb_uri":
                    ok = validate_mongodb_uri(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()