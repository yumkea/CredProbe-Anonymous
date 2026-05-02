import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        if not tcp_check(host, port, timeout=5):
            return False

        try:
            import redis  # third-party allowed
        except Exception:
            return False

        password = u.password
        db = 0
        if u.path and u.path != "/":
            try:
                db = int(u.path.lstrip("/"))
            except Exception:
                db = 0

        r = redis.Redis(
            host=host,
            port=port,
            password=password,
            db=db,
            ssl=(u.scheme == "rediss"),
            socket_connect_timeout=5,
            socket_timeout=5,
            decode_responses=True,
        )
        resp = r.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content (do not print/redact; only validate)
    redis_candidates = [
        "redis://:TestPass123!@219.223.206.186:6380/0",
        "redis://TestPass123!@219.223.206.186:6380/0",
    ]

    for conn in redis_candidates:
        found_any = True
        ok = False
        try:
            ok = validate_redis_conn(conn)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding-equivalent.
        # If nothing was printed yet, print a single NOT_FOUND? But safer to print INVALID.
        print("[INVALID]")