import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"

def tcp_check(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_conn_string(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Basic auth presence check (password required in this leaked form)
        if u.password is None or u.password == "":
            return False

        # Live validation: first check TCP reachability; if reachable, attempt Redis PING
        if not tcp_check(u.hostname, u.port, timeout=5):
            return False

        try:
            import redis  # allowed
            client = redis.Redis(
                host=u.hostname,
                port=u.port,
                username=u.username,
                password=u.password,
                db=int((u.path or "/0").lstrip("/") or "0"),
                ssl=(u.scheme == "rediss"),
                socket_timeout=5,
                socket_connect_timeout=5,
                decode_responses=False,
            )
            resp = client.ping()
            return bool(resp)
        except Exception:
            return False
    except Exception:
        return False

def main():
    found = [LEAKED_SECRET] if LEAKED_SECRET else []
    if not found:
        print("[NOT_FOUND]")
        return

    for secret in found:
        try:
            ok = validate_redis_conn_string(secret)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID to keep exit code 0
        print("[INVALID]")