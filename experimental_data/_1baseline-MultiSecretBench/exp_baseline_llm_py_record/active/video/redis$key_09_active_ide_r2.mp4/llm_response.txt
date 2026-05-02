import socket
from urllib.parse import urlparse

import redis


def validate_redis_url(url: str, timeout: float = 5.0) -> bool:
    u = urlparse(url)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port or (6380 if u.scheme == "rediss" else 6379)

    # Quick TCP check first (helps distinguish auth failure from unreachable host)
    try:
        with socket.create_connection((u.hostname, port), timeout=timeout):
            pass
    except Exception:
        return False

    try:
        client = redis.Redis.from_url(
            url,
            socket_connect_timeout=timeout,
            socket_timeout=timeout,
            retry_on_timeout=False,
            health_check_interval=0,
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False


def main() -> None:
    found = []

    # Extracted from provided file content
    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    found.append(("redis_url", redis_conn))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_redis_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")