import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "null", "none", "dummy"
    }
    return s in placeholders

def validate_redis_conn(conn_str, timeout=5):
    try:
        if not conn_str.startswith(("redis://", "rediss://")):
            return False
        u = urlparse(conn_str)
        if not u.hostname or not u.port:
            return False
        if is_placeholder(conn_str):
            return False
        sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        sock.settimeout(timeout)
        # Redis PING over RESP
        sock.sendall(b"*1\r\n$4\r\nPING\r\n")
        data = sock.recv(128)
        sock.close()
        if b"+PONG" in data or b"-NOAUTH" in data or b"-WRONGPASS" in data or b"-ERR" in data:
            return True
        return False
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
        m = re.search(r"LEAKED_SECRET_VALUE=(redis[s]?://[^\s]+)", content)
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