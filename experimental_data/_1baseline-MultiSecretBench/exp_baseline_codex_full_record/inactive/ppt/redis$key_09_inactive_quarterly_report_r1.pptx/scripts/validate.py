import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "secret", "token", "apikey", "api_key"
    }
    return s in placeholders

def validate_redis_conn(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        # Live reachability check (timeout required)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        # Credential presence/quality check
        pwd = p.password or ""
        if len(pwd) < 8 or is_placeholder(pwd):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass124!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []

        m = re.search(r'Credential:\s*(redis://[^\s]+)', content, re.IGNORECASE)
        if m:
            found.append(("redis", m.group(1).strip()))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()