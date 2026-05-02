import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample", "password"
    }
    return v in placeholders

def validate_redis_connection_string(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
        redis_matches = re.findall(r'rediss?://[^\s\'"<>]+', text)
        for conn in redis_matches:
            results.append("[VALID]" if validate_redis_connection_string(conn) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")