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
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if not user or not pwd:
            return False
        # Live-ish validation per spec: TCP reachability to host:port
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    outputs = []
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

    try:
        # Detect MongoDB URI(s)
        mongo_candidates = set(re.findall(r'\bmongodb(?:\+srv)?://[^\s"\'<>]+', text))
        for uri in sorted(mongo_candidates):
            try:
                outputs.append("[VALID]" if validate_mongodb_uri(uri) else "[INVALID]")
            except Exception:
                outputs.append("[INVALID]")
    except Exception:
        outputs = []

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happened.
        # If nothing was printed yet, print INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass