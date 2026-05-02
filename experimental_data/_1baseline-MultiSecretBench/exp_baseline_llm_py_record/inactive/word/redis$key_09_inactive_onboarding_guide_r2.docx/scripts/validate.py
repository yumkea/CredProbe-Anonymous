import socket
import sys
from urllib.parse import urlparse

def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        found = []
        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        found.append(("redis_conn", redis_conn))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, v in found:
            ok = validate_redis_url(v, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()