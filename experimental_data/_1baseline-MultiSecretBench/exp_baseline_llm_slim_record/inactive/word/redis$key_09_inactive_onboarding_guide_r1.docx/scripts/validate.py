import socket
import sys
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
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        path = (p.path or "").lstrip("/")
        if path and not path.isdigit():
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    labels = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    try:
        labels.append("[VALID]" if validate_redis_url(redis_conn) else "[INVALID]")
    except Exception:
        labels.append("[INVALID]")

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
        sys.exit(0)