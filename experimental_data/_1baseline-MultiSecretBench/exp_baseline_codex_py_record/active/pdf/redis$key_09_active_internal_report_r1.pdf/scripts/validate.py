import redis
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        host = parsed.hostname
        port = parsed.port or (6380 if parsed.scheme == "rediss" else 6379)
        password = parsed.password
        db = 0
        if parsed.path and parsed.path.strip("/").isdigit():
            db = int(parsed.path.strip("/"))
        client = redis.Redis(
            host=host,
            port=port,
            password=password,
            db=db,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(parsed.scheme == "rediss"),
            decode_responses=True
        )
        pong = client.ping()
        return bool(pong)
    except Exception:
        return False

if __name__ == "__main__":
    findings = [
        ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0")
    ]
    try:
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis_conn":
                    print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        for _ in findings if findings else [None]:
            print("[INVALID]")