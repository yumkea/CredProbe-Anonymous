import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "your_password"
    }
    return s in placeholders

def validate_redis_conn(conn: str) -> bool:
    try:
        if not re.match(r"^rediss?://", conn):
            return False
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        # live connectivity check (timeout required)
        sock = socket.create_connection((u.hostname, port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        redis_matches = re.findall(r"(rediss?://[^\s]+)", content)
        for m in redis_matches:
            findings.append(("redis", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if is_placeholder(v):
                print("[INVALID]")
                continue
            if t == "redis":
                print("[VALID]" if validate_redis_conn(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()