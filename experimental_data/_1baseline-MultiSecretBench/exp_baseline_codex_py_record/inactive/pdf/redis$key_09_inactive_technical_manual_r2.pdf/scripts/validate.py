import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def main():
    try:
        text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: inactive
Exact Credential: redis://:TestPass124!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation."""
        findings = re.findall(r'rediss?://[^\s\'"]+', text)
        if not findings:
            print("[NOT_FOUND]")
            return
        for f in findings:
            if validate_redis_connection_string(f):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()