import re
from urllib.parse import urlparse
import socket

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "test", "example", "your_key_here", "changeme", "todo",
        "<placeholder>", "placeholder", "null", "none", "dummy"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        if p.username not in (None, ""):
            return False
        if p.password is None or len(p.password) < 1:
            return False
        if is_placeholder(p.password):
            return False
        db_ok = True
        if p.path and p.path != "/":
            db_ok = bool(re.fullmatch(r"/\d+", p.path))
        if not db_ok:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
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
        if not m:
            print("[NOT_FOUND]")
            return
        redis_url = m.group(1).strip()
        if validate_redis_url(redis_url):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()