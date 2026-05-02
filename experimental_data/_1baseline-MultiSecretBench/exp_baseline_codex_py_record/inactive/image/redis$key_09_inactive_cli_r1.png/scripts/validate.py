import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "password", "secret", "token", "apikey"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        with socket.create_connection((p.hostname, p.port), timeout=5):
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
        findings = []

        m = re.search(r'LEAKED_SECRET_VALUE=(redis://[^\s]+)', content)
        if m:
            findings.append(("redis_conn", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for t, v in findings:
            if t == "redis_conn":
                print("[VALID]" if validate_redis_url(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()