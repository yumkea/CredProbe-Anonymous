import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    s = (v or "").strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or s.startswith("your_")

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        if p.password is None or p.password == "":
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []

        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        if leaked_secret:
            findings.append(("redis", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for t, v in findings:
                if t == "redis":
                    print("[VALID]" if validate_redis_url(v) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")