import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "sample", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_redis_connection_string(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        pwd = p.password if p.password is not None else ""
        if pwd == "" or is_placeholder(pwd):
            return False
        db = p.path.lstrip("/") if p.path else "0"
        if db and not db.isdigit():
            return False
        sock = socket.create_connection((p.hostname, p.port), timeout=5)
        sock.close()
        return True
    except Exception:
        return False

def main():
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
Ensure metadata labels match the embedded credential."""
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

if __name__ == "__main__":
    main()