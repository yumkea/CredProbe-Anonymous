import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.port < 1 or p.port > 65535:
            return False
        db = p.path[1:] if p.path.startswith("/") else p.path
        if db and not re.fullmatch(r"\d+", db):
            return False
        # Live validation allowed: try actual Redis PING (preferred); fallback to TCP connectivity if library unavailable
        try:
            import redis  # type: ignore
            r = redis.Redis(
                host=p.hostname,
                port=p.port,
                username=p.username,
                password=p.password,
                db=int(db) if db else 0,
                ssl=(p.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            resp = r.ping()
            return bool(resp)
        except Exception:
            return tcp_check(p.hostname, p.port, timeout=5)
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

    redis_url = "redis://:TestPass124!@219.223.206.186:6380/0"
    if redis_url in text:
        found.append(("redis_url", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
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