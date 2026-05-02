import re
import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username not in (None, ""):
            return False
        if p.password is None or p.password == "":
            return False
        if not p.path or not re.fullmatch(r"/\d+", p.path):
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    x = v.strip().lower()
    placeholders = {
        "", "xxx", "changeme", "todo", "example", "test",
        "your_key_here", "<placeholder>", "placeholder", "none", "null"
    }
    return x in placeholders

if __name__ == "__main__":
    results = []
    try:
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        results.append("[VALID]" if validate_redis_url(redis_conn) else "[INVALID]")

        generic_secret_value = "TestPass123!"
        if is_placeholder(generic_secret_value) or len(generic_secret_value) < 8:
            results.append("[INVALID]")
        else:
            results.append("[VALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")