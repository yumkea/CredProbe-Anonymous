import re
from urllib.parse import urlparse
import redis

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or 6379
        db = 0
        if p.path and p.path != "/":
            try:
                db = int(p.path.lstrip("/"))
            except Exception:
                return False
        password = p.password
        client = redis.Redis(
            host=p.hostname,
            port=port,
            db=db,
            password=password,
            socket_connect_timeout=5,
            socket_timeout=5,
            ssl=(p.scheme == "rediss"),
        )
        return bool(client.ping())
    except Exception:
        return False

def main():
    try:
        text = "redis://:TestPass124!@219.223.206.186:6380/0"
        found = re.findall(r"redis(?:s)?://[^\s'\"<>]+", text)
        if not found:
            print("[NOT_FOUND]")
            return
        for item in found:
            if validate_redis_conn(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()