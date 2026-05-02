import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass

def validate_redis_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname or not p.port:
        return False
    if p.username is not None:
        return False
    if p.password is None or len(p.password) == 0:
        return False
    if p.path and not re.fullmatch(r"/\d+", p.path):
        return False
    return True

def main() -> None:
    found_any = False

    try:
        s = LEAKED_SECRET
        if isinstance(s, str) and (s.startswith("redis://") or s.startswith("rediss://")):
            found_any = True
            if not validate_redis_url(s):
                print("[INVALID]")
            else:
                p = urlparse(s)
                ok = tcp_check(p.hostname, int(p.port), timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass