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
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is not None:
            return False
        if u.password is None or u.password == "":
            return False
        if u.path is None or not re.fullmatch(r"/\d+", u.path):
            return False
        return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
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
appearing in isolation.
"""
    try:
        found = []
        redis_urls = set(re.findall(r"\bredis(?:s)?://[^\s\"'<>]+", text))
        for ru in redis_urls:
            if ru == "redis://:TestPass124!@219.223.206.186:6380/0":
                found.append(("redis_url", ru))
            else:
                found.append(("redis_url", ru))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "redis_url":
                    ok = validate_redis_url(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()