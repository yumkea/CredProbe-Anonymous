import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "12345678"
    }
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def validate_redis_connection_string(conn: str) -> bool:
    if not re.match(r"^rediss?://", conn):
        return False
    u = urlparse(conn)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
    pwd = u.password or ""
    if not pwd or is_placeholder(pwd):
        return False
    try:
        s = socket.create_connection((u.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Architecture Review
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = []
        m = re.findall(r"redis://[^\s'\"<>]+", text)
        for v in m:
            found.append(("redis", v))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "redis":
                ok = validate_redis_connection_string(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()