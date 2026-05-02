import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(redis_url):
    try:
        p = urlparse(redis_url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            s.settimeout(5)
            data = s.recv(1024)
            if b"+PONG" in data or b"-NOAUTH" in data or b"-WRONGPASS" in data:
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation."""
        matches = re.findall(r'rediss?://[^\s\'"<>]+', text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if validate_redis_conn(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()