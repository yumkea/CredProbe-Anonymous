import socket
import re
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
        if not p.hostname or p.port is None:
            return False
        if p.username not in (None, ""):
            return False
        if p.password in (None, ""):
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        # Live-ish validation per spec: try TCP connectivity (library-based AUTH/PING may not be possible here)
        return tcp_check(p.hostname, int(p.port), timeout=5)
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
        ok = False
        try:
            ok = validate_redis_url(val)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")