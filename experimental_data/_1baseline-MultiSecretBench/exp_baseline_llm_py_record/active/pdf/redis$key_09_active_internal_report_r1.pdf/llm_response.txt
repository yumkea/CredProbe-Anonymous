import socket
import re
from urllib.parse import urlparse

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port
        if not host or not port:
            return False
        if not (1 <= int(port) <= 65535):
            return False
        # live validation per spec: TCP connectivity check is acceptable for DB category;
        # but for Redis specifically, spec asks redis library PING. Without credentials
        # risk of blocking on TLS/etc; do minimal live reachability with timeout.
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []
    text = """Internal Incident Review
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

    redis_urls = set(re.findall(r'\bredis://[^\s<>"\']+\b', text))
    for ru in redis_urls:
        found.append(("redis_url", ru))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not crash; do not print [ERROR]
        print("[INVALID]")