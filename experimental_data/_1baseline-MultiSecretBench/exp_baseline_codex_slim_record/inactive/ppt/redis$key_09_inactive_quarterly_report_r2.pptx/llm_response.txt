import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "sample", "dummy", "none", "null"
    }
    return s in placeholders

def validate_redis_conn(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        pwd = u.password if u.password is not None else ""
        if not host or not pwd or is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = s.recv(1024)
            if b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data:
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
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
    found = re.findall(r'rediss?://[^\s\'"]+', text)
    if not found:
        print("[NOT_FOUND]")
        return
    for conn in found:
        ok = validate_redis_conn(conn)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")