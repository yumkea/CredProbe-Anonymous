import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("redis", "rediss"):
        return False
    host = p.hostname
    port = p.port or (6380 if p.scheme == "rediss" else 6379)
    if not host or port <= 0 or port > 65535:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found_any = False

    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    if redis_uri:
        found_any = True
        try:
            ok = validate_redis_conn(redis_uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")