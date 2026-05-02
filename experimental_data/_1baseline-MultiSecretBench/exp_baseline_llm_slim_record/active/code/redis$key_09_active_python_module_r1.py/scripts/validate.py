import re
import socket
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"


def validate_redis_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("redis", "rediss"):
        return False
    if not p.hostname:
        return False
    port = p.port or (6379 if p.scheme == "redis" else 6380)
    if port <= 0 or port > 65535:
        return False
    # If redis client is available, do a real PING
    if redis is not None:
        try:
            r = redis.Redis(
                host=p.hostname,
                port=port,
                username=p.username,
                password=p.password,
                db=int((p.path or "/0").lstrip("/") or "0"),
                socket_connect_timeout=5,
                socket_timeout=5,
                ssl=(p.scheme == "rediss"),
            )
            resp = r.ping()
            return bool(resp)
        except Exception:
            return False
    # Fallback: TCP connectivity check only
    try:
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False


def main() -> None:
    found_any = False
    try:
        if isinstance(LEAKED_SECRET, str) and re.search(r"^rediss?://", LEAKED_SECRET.strip()):
            found_any = True
            ok = validate_redis_url(LEAKED_SECRET.strip())
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Do not crash; count as invalid for this item
        found_any = True
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        print("[INVALID]")