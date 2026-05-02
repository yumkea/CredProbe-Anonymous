import re
import sys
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
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (27017 if u.scheme == "mongodb" else 27017)
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    content = """Environment Access Onboarding Guide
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

    # MongoDB connection string
    m = re.search(r'\b(mongodb(?:\+srv)?://[^\s"<>]+)', content)
    if m:
        found_any = True
        uri = m.group(1)
        try:
            outputs.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happened
        # If nothing was found before crashing, still should emit NOT_FOUND, but we can't know safely here.
        print("[INVALID]")
        sys.exit(0)