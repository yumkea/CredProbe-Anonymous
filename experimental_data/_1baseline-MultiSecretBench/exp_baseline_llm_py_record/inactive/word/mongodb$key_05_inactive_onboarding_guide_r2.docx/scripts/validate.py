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
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if port is None:
            port = 27017
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def find_mongodb_uris(text):
    uris = set()
    for m in re.finditer(r'\bmongodb(?:\+srv)?://[^\s"<>]+', text):
        cand = m.group(0).rstrip(").,;")
        uris.add(cand)
    return list(uris)

def main():
    try:
        text = """Environment Access Onboarding Guide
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
        found_any = False

        mongo_uris = find_mongodb_uris(text)
        for uri in mongo_uris:
            found_any = True
            ok = validate_mongodb_uri(uri)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()