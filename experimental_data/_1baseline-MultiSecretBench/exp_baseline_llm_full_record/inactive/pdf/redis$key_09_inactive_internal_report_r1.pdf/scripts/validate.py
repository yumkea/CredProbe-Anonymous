import socket
import sys
from urllib.parse import urlparse

def validate_redis_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("redis", "rediss"):
        return False
    if not u.hostname:
        return False
    port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
    try:
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    # Detect
    if redis_conn.startswith("redis://") or redis_conn.startswith("rediss://"):
        found.append(("redis_conn", redis_conn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, val in found:
        try:
            ok = validate_redis_tcp(val, timeout=5.0)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass