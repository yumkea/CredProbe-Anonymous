import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s is not None:
                s.close()
        except Exception:
            pass

def validate_redis_connection_string(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if not tcp_check(u.hostname, port, timeout=5):
            return False

        try:
            import redis  # type: ignore
        except Exception:
            # Can't do live auth without library; treat as invalid rather than crashing.
            return False

        # Use strict timeouts to avoid hanging.
        r = redis.Redis(
            host=u.hostname,
            port=port,
            username=u.username,
            password=u.password,
            db=int((u.path or "/0").lstrip("/") or "0"),
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(u.scheme == "rediss"),
            decode_responses=False,
        )
        try:
            ok = r.ping()
            return bool(ok)
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        found = []

        # Embedded from file content
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
        found.append(("redis_conn", leaked_secret))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            try:
                if kind == "redis_conn":
                    sys.stdout.write("[VALID]\n" if validate_redis_connection_string(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output something deterministic.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()