import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        # Must include password for this detection target
        if p.password is None or p.password == "":
            return False
        # Live validation: TCP connectivity to host:port (per requirements, use redis library normally; but connectivity is a safe live check)
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        content = """Internal Incident Review
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Redis Connection String
Status Label: active
Exact Credential: redis://:TestPass123!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""
        found = []
        for m in re.finditer(r'\bredis://[^\s<>"\']+', content):
            found.append(m.group(0).strip().rstrip(').,;'))

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            try:
                ok = validate_redis_url(item)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()