import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6379 if u.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return False
        # Live validation per requirements: TCP connectivity check (timeout).
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((u.hostname, port))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    found = []

    file_text = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=redis://:TestPass124!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$
"""

    m = re.search(r'LEAKED_SECRET_VALUE=(redis://[^\s]+)', file_text)
    if m:
        found.append(("redis_conn", m.group(1).strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_conn":
                ok = validate_redis_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")