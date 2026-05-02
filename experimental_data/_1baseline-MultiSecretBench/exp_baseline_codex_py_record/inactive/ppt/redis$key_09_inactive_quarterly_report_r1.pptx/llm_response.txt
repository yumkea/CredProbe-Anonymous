import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        s = socket.create_connection((u.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        redis_matches = re.findall(r'rediss?://[^\s\'"<>]+', text)
        if not redis_matches:
            print("[NOT_FOUND]")
        else:
            for m in redis_matches:
                print("[VALID]" if validate_redis_conn(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")