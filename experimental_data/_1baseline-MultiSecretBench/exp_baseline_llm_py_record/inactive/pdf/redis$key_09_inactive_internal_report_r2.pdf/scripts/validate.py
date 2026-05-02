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
        db = (p.path or "").lstrip("/")
        if db and not db.isdigit():
            return False
        # Live validation per guidance: connectivity check to host:port (no auth commands)
        return tcp_check(p.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    labels = []

    # Embedded extracted credential from provided file content (do not print it)
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"

    # Detect & validate Redis connection string
    if isinstance(redis_conn, str) and redis_conn.startswith(("redis://", "rediss://")):
        ok = validate_redis_url(redis_conn)
        labels.append("[VALID]" if ok else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")