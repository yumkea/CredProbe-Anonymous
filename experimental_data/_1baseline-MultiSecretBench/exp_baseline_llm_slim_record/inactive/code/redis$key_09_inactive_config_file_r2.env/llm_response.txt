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
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if port < 1 or port > 65535:
            return False
        # Basic format checks: optional password, db index path
        if p.path and not re.fullmatch(r"/\d+", p.path):
            return False
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
    found.append(("redis_url", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")