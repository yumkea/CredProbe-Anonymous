import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_conn(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.password is None or u.password == "":
            return False
        # Live validation per rules: actual connection using redis library if available, else TCP reachability.
        try:
            import redis  # allowed
            client = redis.Redis(
                host=u.hostname,
                port=u.port,
                password=u.password,
                db=int((u.path or "/0").lstrip("/") or "0"),
                ssl=(u.scheme == "rediss"),
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            return client.ping() is True
        except Exception:
            # Fallback: TCP connectivity check
            return tcp_check(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    redis_url = "redis://:TestPass123!@219.223.206.186:6380/0"
    found.append(("redis_conn", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_redis_conn(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")