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
        port = p.port if p.port is not None else (6379 if p.scheme == "redis" else 6380)
        if port < 1 or port > 65535:
            return False
        # Live validation: TCP connectivity only (no auth attempt required by spec)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    # Confirm it is present as a redis connection string
    if re.search(r"\bredis://", redis_conn):
        found_any = True
        ok = False
        try:
            ok = validate_redis_url(redis_conn)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")