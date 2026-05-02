import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "token", "api_key"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_conn(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        pwd = u.password or ""
        if is_placeholder(pwd):
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            s.settimeout(5)
            payload = b"*1\r\n$4\r\nPING\r\n"
            s.sendall(payload)
            data = s.recv(128)
            if data and (b"PONG" in data or b"+OK" in data or b"-NOAUTH" in data):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'rediss?://[^\s\'"]+', content)
        if not found:
            print("[NOT_FOUND]")
            return
        for item in found:
            if validate_redis_conn(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()