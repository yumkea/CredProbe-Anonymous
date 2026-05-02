import re
import socket
from urllib.parse import urlparse

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "placeholder", "null", "none"
    }
    if v in placeholders:
        return True
    if "your_" in v or "replace_me" in v:
        return True
    return False

def validate_redis_connection_string(conn: str) -> bool:
    try:
        if not re.match(r"^rediss?://", conn):
            return False
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6380 if u.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False

        if is_placeholder(conn):
            return False

        s = socket.create_connection((u.hostname, port), timeout=5)
        s.settimeout(5)
        try:
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = s.recv(128)
            if data and (b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_credential = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis", redis_credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "redis":
                    print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")