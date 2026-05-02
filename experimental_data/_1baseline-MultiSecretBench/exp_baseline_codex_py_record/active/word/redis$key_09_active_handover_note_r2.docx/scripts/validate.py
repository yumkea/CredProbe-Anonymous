import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = (value or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "placeholder", "your_password"
    }
    return v in placeholders or v.startswith("your_")

def validate_redis_connection_string(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        password = p.password
        if not host or password is None:
            return False
        if is_placeholder(password):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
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
        pattern = r'rediss?://[^\s\'"<>]+'
        found = re.findall(pattern, text)
        if not found:
            print("[NOT_FOUND]")
            return
        for conn in found:
            if validate_redis_connection_string(conn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()