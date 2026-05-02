import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "your_key_here", "your_api_key_here",
        "<placeholder>", "example", "test", "dummy", "none", "null"
    }
    if s in placeholders:
        return True
    if "placeholder" in s or "your_" in s:
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False
        sock = socket.create_connection((p.hostname, port), timeout=5)
        try:
            return True
        finally:
            sock.close()
    except Exception:
        return False

if __name__ == "__main__":
    outputs = []
    try:
        content = """user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Redis Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=redis://:TestPass124!@219.223.206.186:6380/0
LOG_LEVEL=info
user@devbox:~/project$"""
        m = re.search(r"LEAKED_SECRET_VALUE=(redis://[^\s]+)", content)
        if m:
            redis_url = m.group(1).strip()
            outputs.append("[VALID]" if validate_redis_url(redis_url) else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")