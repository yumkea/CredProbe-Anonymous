import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        if p.path and not re.fullmatch(r"/\d+", p.path):
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        found_any = False

        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        found_any = True
        if validate_redis_url(redis_conn):
            print("[VALID]")
        else:
            print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()