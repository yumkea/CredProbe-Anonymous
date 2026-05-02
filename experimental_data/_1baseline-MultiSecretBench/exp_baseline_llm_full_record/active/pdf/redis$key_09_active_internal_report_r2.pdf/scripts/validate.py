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
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        # Live validation required: attempt TCP connectivity (auth not verifiable without redis library connect)
        return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False
    try:
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        found_any = True
        ok = validate_redis_url(redis_conn)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid
        print("[INVALID]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0, avoid pipeline [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)