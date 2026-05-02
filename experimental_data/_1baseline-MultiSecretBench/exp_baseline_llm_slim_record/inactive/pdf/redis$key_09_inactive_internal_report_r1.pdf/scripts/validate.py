import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not port:
            return False
        s = socket.create_connection((host, port), timeout=5.0)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def find_secrets(text: str):
    found = []
    for m in re.finditer(r"\bredis://[^\s'\"<>]+", text):
        found.append(("redis_url", m.group(0)))
    return found

def main():
    text = """Internal Incident Review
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
appearing in isolation.
"""
    secrets = find_secrets(text)
    if not secrets:
        print("[NOT_FOUND]")
        return

    for kind, val in secrets:
        try:
            if kind == "redis_url":
                ok = validate_redis_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")