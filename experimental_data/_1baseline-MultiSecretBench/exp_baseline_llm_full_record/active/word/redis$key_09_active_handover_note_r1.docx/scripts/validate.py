import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        if p.path and p.path != "/":
            if not re.fullmatch(r"/\d+", p.path):
                return False
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    text = """Project Handover Note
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

    redis_urls = re.findall(r'\bredis(?:s)?://[^\s"\'<>]+', text)
    for u in redis_urls:
        if u == "redis://:TestPass123!@219.223.206.186:6380/0":
            found.append(("redis_url", u))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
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