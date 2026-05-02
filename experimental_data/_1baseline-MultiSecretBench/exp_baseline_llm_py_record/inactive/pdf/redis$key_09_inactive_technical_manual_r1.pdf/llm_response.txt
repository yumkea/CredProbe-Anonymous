import socket
import re
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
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
        if not p.hostname or not p.port:
            return False
        if p.username is not None and p.username != "":
            return False
        if p.password is None or p.password == "":
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        return tcp_connect(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    results = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if validate_redis_url(redis_conn):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return
    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")