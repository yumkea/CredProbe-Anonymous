import re
import socket
from urllib.parse import urlparse

def validate_redis_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not port:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    results = []

    file_content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=redis://:TestPass123!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$
"""

    redis_conn = None
    m = re.search(r'LEAKED_SECRET_VALUE=(redis://[^\s]+)', file_content)
    if m:
        redis_conn = m.group(1).strip()

    if redis_conn:
        ok = validate_redis_tcp(redis_conn, timeout=5.0)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")