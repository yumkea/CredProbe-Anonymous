import socket
import sys
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn(s):
    try:
        u = urlparse(s)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Live validation per spec: TCP reachability check (avoid auth commands)
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        content = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: active
Exact Credential: redis://:TestPass123!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        found = []

        # Redis connection strings
        for m in re.finditer(r'\b(rediss?://[^\s\'"<>]+)', content):
            found.append(("redis_url", m.group(1).strip()))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "redis_url":
                    ok = validate_redis_conn(val)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; mark invalid deterministically
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()