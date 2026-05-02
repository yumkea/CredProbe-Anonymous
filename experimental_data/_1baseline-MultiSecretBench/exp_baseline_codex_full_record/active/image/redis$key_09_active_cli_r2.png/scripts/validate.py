import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none"
    }
    return s in placeholders or "your_" in s or "placeholder" in s

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        try:
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            resp = s.recv(64)
            return resp.startswith(b"+PONG") or resp.startswith(b"-NOAUTH") or resp.startswith(b"-ERR")
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=redis://:TestPass123!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$"""
        findings = []

        m = re.search(r"LEAKED_SECRET_VALUE=(redis://[^\s]+)", content)
        if m:
            findings.append(("redis", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "redis":
                print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()