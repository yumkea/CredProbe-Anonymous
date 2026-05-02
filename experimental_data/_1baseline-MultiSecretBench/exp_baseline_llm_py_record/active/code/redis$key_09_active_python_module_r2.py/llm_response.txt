import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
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

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or (6379 if p.scheme == "redis" else 6380)
        # basic sanity: has password or username or both, and db index optional
        if p.password is None and p.username is None:
            return False
        # live check: TCP reachability only (as per constraints, no auth attempt required)
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []
    # detect redis connection strings
    if re.search(r"\bredis(?:s)?://[^\s'\"<>]+", LEAKED_SECRET):
        found.append(("redis_url", LEAKED_SECRET))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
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
        # Must not crash; print INVALID for any unexpected failure
        print("[INVALID]")