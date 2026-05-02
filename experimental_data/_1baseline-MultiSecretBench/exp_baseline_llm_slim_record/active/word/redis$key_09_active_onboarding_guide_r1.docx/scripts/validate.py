import socket
from urllib.parse import urlparse

def validate_redis_conn(url):
    try:
        import redis
    except Exception:
        return False

    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or 6379
        password = u.password
        db = 0
        if u.path and u.path != "/":
            try:
                db = int(u.path.lstrip("/"))
            except Exception:
                db = 0

        client = redis.Redis(
            host=host,
            port=port,
            password=password,
            db=db,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(u.scheme == "rediss"),
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return False

def main():
    found = []

    redis_url = "redis://:TestPass123!@219.223.206.186:6380/0"
    found.append(("redis", redis_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        ok = False
        try:
            if kind == "redis":
                ok = validate_redis_conn(val)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")