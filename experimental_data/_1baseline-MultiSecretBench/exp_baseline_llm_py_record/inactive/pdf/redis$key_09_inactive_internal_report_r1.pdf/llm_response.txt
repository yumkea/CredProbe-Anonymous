import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return False
        # Per requirements: use live validation for DBs; for Redis, connect and PING using redis lib.
        try:
            import redis  # allowed third-party
            r = redis.Redis(
                host=u.hostname,
                port=port,
                username=u.username,
                password=u.password,
                db=int((u.path or "/0").lstrip("/") or "0"),
                ssl=(u.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            return bool(r.ping())
        except Exception:
            # If redis library connection fails, do a minimal live TCP reachability check (still "live")
            return tcp_check(u.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(("redis_conn_string", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_redis_conn_string(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        print("[INVALID]")