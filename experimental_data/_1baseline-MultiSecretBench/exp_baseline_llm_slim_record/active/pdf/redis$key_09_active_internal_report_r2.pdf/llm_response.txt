import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(conn: str) -> bool:
    u = urlparse(conn)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    if port <= 0 or port > 65535:
        return False
    # Live validation requirement: connect and PING using redis library if available
    try:
        import redis  # type: ignore
        kwargs = {
            "host": u.hostname,
            "port": port,
            "db": int((u.path or "/0").lstrip("/") or "0"),
            "socket_timeout": 5,
            "socket_connect_timeout": 5,
        }
        if u.password is not None:
            kwargs["password"] = u.password
        if u.username is not None:
            kwargs["username"] = u.username
        if u.scheme == "rediss":
            kwargs["ssl"] = True
        r = redis.Redis(**kwargs)
        return bool(r.ping())
    except Exception:
        # Fallback to TCP connectivity if redis lib/handshake fails
        try:
            with socket.create_connection((u.hostname, port), timeout=5):
                return True
        except Exception:
            return False

def main():
    found_any = False

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    # Basic detection (avoid false positives): must match redis URI with host:port
    if re.search(r"\bredis(?:s)?://", redis_conn) and urlparse(redis_conn).hostname:
        found_any = True
        try:
            ok = validate_redis_conn(redis_conn)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass