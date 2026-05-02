import socket
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(value):
    if value is None:
        return True
    v = value.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none"
    }
    return v in placeholders

if __name__ == "__main__":
    results = []
    try:
        redis_location = "redis://:TestPass123!@219.223.206.186:6380/0"
        if redis_location:
            if is_placeholder(redis_location):
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_redis_url(redis_location) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)