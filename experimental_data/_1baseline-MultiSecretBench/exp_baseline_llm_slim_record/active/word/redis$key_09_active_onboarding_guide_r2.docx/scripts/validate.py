import socket
import sys
from urllib.parse import urlparse

def validate_redis_url_tcp(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not port:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    found.append(("redis_conn", redis_conn))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        ok = validate_redis_url_tcp(val, timeout=5.0)
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)