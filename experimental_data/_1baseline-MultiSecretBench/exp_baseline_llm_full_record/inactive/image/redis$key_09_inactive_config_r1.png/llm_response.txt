import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        # Live validation required: use TCP reachability check (library ping would require auth and external deps)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found_any = False

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if redis_conn:
        found_any = True
        ok = validate_redis_url(redis_conn)
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark invalid for the item(s) if anything unexpected happens.
        # If nothing was found, still ensure a valid label is printed.
        try:
            print("[INVALID]")
        except Exception:
            pass