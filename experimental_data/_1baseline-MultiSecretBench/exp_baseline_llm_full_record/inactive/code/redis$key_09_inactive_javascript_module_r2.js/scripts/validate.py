import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(redis_url):
    try:
        u = urlparse(redis_url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6379 if u.scheme == "redis" else 6380)
        if not (1 <= int(port) <= 65535):
            return False
        # Live validation per instructions: connectivity check
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False

    leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
    if leaked_secret and leaked_secret.startswith(("redis://", "rediss://")):
        found_any = True
        try:
            ok = validate_redis_url(leaked_secret)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; also must not output [ERROR]
        print("[INVALID]")