import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str, timeout=5):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=timeout)
        s.settimeout(timeout)
        try:
            s.sendall(b"PING\r\n")
            data = s.recv(64)
            if data:
                return True
            return True
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    outputs = []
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
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
        redis_matches = re.findall(r'rediss?://[^\s\'"<>]+', text)
        if not redis_matches:
            print("[NOT_FOUND]")
        else:
            for conn in redis_matches:
                ok = validate_redis_conn(conn, timeout=5)
                outputs.append("[VALID]" if ok else "[INVALID]")
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")