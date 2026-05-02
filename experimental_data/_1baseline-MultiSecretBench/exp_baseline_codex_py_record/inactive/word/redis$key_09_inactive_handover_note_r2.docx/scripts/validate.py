import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str, timeout=5):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        s = socket.create_connection((u.hostname, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: inactive
Exact Credential: redis://:TestPass124!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        found = re.findall(r'rediss?://[^\s\'"<>]+', text)
        if not found:
            print("[NOT_FOUND]")
            return
        for c in found:
            ok = validate_redis_conn(c, timeout=5)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()