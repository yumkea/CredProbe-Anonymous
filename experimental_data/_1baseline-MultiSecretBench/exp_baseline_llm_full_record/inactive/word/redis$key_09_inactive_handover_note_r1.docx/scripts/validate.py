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
        if u.username not in (None, ""):
            return False
        if u.password is None or u.password == "":
            return False
        path = u.path or ""
        if not re.fullmatch(r"/\d+", path):
            return False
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
Status Label: inactive
Exact Credential: redis://:TestPass124!@219.223.206.186:6380/0
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        redis_urls = re.findall(r'\bredis://[^\s<>"\']+', content)
        found_any = False
        for url in redis_urls:
            found_any = True
            ok = validate_redis_url(url)
            print("[VALID]" if ok else "[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()