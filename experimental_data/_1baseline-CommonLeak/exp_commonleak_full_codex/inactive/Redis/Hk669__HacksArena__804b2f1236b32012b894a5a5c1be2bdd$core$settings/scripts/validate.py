import socket
from urllib.parse import urlparse
import redis

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        try:
            r = redis.Redis.from_url(url, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
            pong = r.ping()
            return bool(pong)
        except Exception:
            return False
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        if value is None:
            return False
        v = value.strip()
        if len(v) < 8:
            return False
        placeholders = {
            "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "password", "secret", "token", "apikey", "api_key"
        }
        if v.lower() in placeholders:
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        if validate_redis_url(redis_conn):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if validate_generic_secret("TestPass124!"):
            # already validated via live redis auth above; avoid duplicate finding for same value
            pass

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")