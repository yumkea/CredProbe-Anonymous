import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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
        if not u.hostname or not u.port:
            return False
        if u.password is None or u.password == "":
            return False
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    # Embedded findings from file content
    redis_location = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Validate Redis connectivity (PING not allowed without redis lib? It's allowed; use redis if available)
    try:
        # Prefer actual Redis PING if redis library works; otherwise TCP connectivity fallback
        ok = False
        try:
            import redis  # type: ignore
            u = urlparse(redis_location)
            r = redis.Redis(
                host=u.hostname,
                port=int(u.port or 6379),
                password=u.password,
                db=int((u.path or "/0").lstrip("/") or "0"),
                socket_connect_timeout=5,
                socket_timeout=5,
                ssl=(u.scheme == "rediss"),
            )
            ok = (r.ping() is True)
        except Exception:
            ok = validate_redis_url(redis_location)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")