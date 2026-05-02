import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """user@devbox:~/project$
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

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6379 if p.scheme == "redis" else 6380)
        if not host or not (1 <= int(port) <= 65535):
            return False
        if p.password is None or len(p.password) == 0:
            return False
        db = 0
        if p.path and p.path != "/":
            if not re.fullmatch(r"/\d+", p.path):
                return False
            db = int(p.path[1:])
            if db < 0:
                return False
        return tcp_check(host, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found_any = False
        printed = 0

        m = re.search(r"(?m)^\s*LEAKED_SECRET_VALUE\s*=\s*(redis|rediss)://[^\s'\"`]+", FILE_TEXT)
        if m:
            found_any = True
            url = m.group(0).split("=", 1)[1].strip()
            ok = validate_redis_url(url)
            print("[VALID]" if ok else "[INVALID]")
            printed += 1

        if not found_any or printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()