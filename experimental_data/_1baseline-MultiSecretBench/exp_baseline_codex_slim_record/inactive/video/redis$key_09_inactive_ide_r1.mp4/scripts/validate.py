import redis
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port or 6379
        password = parsed.password
        db = 0
        if parsed.path and parsed.path.strip("/"):
            try:
                db = int(parsed.path.strip("/"))
            except Exception:
                return False
        client = redis.Redis(
            host=parsed.hostname,
            port=port,
            password=password,
            db=db,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(parsed.scheme == "rediss"),
            decode_responses=True,
        )
        return bool(client.ping())
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        found = [leaked_secret] if leaked_secret else []
        if not found:
            print("[NOT_FOUND]")
        else:
            for s in found:
                print("[VALID]" if validate_redis_connection_string(s) else "[INVALID]")
    except Exception:
        print("[INVALID]")