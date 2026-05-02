import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "placeholder"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_conn(conn: str) -> str:
    try:
        if is_placeholder(conn):
            return "[INVALID]"
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return "[INVALID]"
        sock = socket.create_connection((host, port), timeout=5)
        try:
            sock.settimeout(5)
            sock.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = sock.recv(64)
            if data and (b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data):
                return "[VALID]"
            return "[INVALID]"
        finally:
            try:
                sock.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def main():
    try:
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Redis Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: redis://:TestPass123!@219.223.206.186:6380/0
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        findings = []

        redis_matches = re.findall(r"redis://[^\s'\"<>]+", text)
        for m in redis_matches:
            findings.append(("redis", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                print(validate_redis_conn(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()