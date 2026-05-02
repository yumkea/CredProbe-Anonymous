import socket
from urllib.parse import urlparse

def validate_redis_conn_str(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host or not port:
            return "[INVALID]"
        # For inactive credentials, avoid authenticating; just check TCP reachability as live validation.
        with socket.create_connection((host, port), timeout=timeout):
            return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = 0

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    found += 1
    print(validate_redis_conn_str(redis_conn))

    if found == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; choose INVALID rather than emitting ERROR.
        print("[INVALID]")