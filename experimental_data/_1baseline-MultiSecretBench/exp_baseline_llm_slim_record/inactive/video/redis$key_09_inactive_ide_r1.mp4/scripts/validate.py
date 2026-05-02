import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass124!@219.223.206.186:6380/0"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_connection_string(uri: str) -> bool:
    u = urlparse(uri)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname or u.port is None:
        return False
    if u.password is None or u.password == "":
        return False
    return True

def validate_redis_live(uri: str) -> bool:
    # Live validation: attempt Redis PING (read-only)
    try:
        import redis  # allowed third-party
        r = redis.Redis.from_url(uri, socket_timeout=5, socket_connect_timeout=5, retry_on_timeout=False)
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    found = []

    if isinstance(LEAKED_SECRET, str) and re.match(r"^rediss?://", LEAKED_SECRET.strip()):
        found.append(("redis_url", LEAKED_SECRET.strip()))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "redis_url":
                if not validate_redis_connection_string(val):
                    print("[INVALID]")
                    continue
                u = urlparse(val)
                # quick TCP reachability check first to avoid slow auth failures if host down
                if not tcp_check(u.hostname, int(u.port), timeout=5.0):
                    print("[INVALID]")
                    continue
                ok = validate_redis_live(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()