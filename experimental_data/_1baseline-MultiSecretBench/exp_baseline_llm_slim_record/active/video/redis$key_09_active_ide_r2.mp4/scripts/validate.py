import socket
import sys
from urllib.parse import urlparse

try:
    import redis  # type: ignore
except Exception:
    redis = None


LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_redis_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = int(u.port or (6380 if u.scheme == "rediss" else 6379))
        if port < 1 or port > 65535:
            return False

        # Prefer actual auth+PING if redis library is available; otherwise fallback to TCP reachability.
        if redis is not None:
            try:
                client = redis.Redis.from_url(url, socket_timeout=5, socket_connect_timeout=5)
                resp = client.ping()
                return bool(resp is True)
            except Exception:
                return False
        else:
            return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False


def main():
    try:
        found = [LEAKED_SECRET] if LEAKED_SECRET else []
        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for s in found:
            sys.stdout.write("[VALID]\n" if validate_redis_url(s) else "[INVALID]\n")
    except Exception:
        # Must not raise; mark as invalid without printing [ERROR]
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()