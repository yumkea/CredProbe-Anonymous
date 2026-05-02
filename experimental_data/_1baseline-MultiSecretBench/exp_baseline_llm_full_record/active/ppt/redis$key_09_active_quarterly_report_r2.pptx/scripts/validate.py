import re
import socket
from urllib.parse import urlparse, unquote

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
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port < 1 or port > 65535:
            return False
        if p.username not in (None, ""):
            return False
        pwd = p.password
        if pwd is None:
            return False
        _ = unquote(pwd)
        db = p.path.lstrip("/")
        if db and not re.fullmatch(r"\d+", db):
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        found_any = False
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"

        labels = []

        if "redis://" in redis_conn or "rediss://" in redis_conn:
            found_any = True
            ok = validate_redis_url(redis_conn)
            labels.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for l in labels:
            print(l)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()