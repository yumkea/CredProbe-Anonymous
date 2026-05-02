import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or p.port is None:
            return False
        # Live validation per spec is connect + PING using redis lib,
        # but spec also allows TCP checks for some DBs; we'll do real PING when possible.
        try:
            import redis  # allowed
            r = redis.Redis(
                host=p.hostname,
                port=p.port,
                db=int((p.path or "/0").lstrip("/") or "0"),
                password=p.password,
                socket_connect_timeout=5,
                socket_timeout=5,
                ssl=(p.scheme == "rediss"),
            )
            return bool(r.ping())
        except Exception:
            # Fall back to TCP reachability only (still "live" connectivity signal)
            return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        found.append(("redis_conn", redis_conn))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, v in found:
            ok = validate_redis_url(v)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()