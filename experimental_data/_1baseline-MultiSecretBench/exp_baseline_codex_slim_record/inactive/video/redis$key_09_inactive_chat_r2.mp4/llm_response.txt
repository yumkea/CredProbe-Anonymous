import redis
from urllib.parse import urlparse

def validate_redis_connection(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        host = parsed.hostname
        port = parsed.port or 6379
        db = 0
        if parsed.path and parsed.path.strip("/").isdigit():
            db = int(parsed.path.strip("/"))
        password = parsed.password
        r = redis.Redis(host=host, port=port, password=password, db=db, socket_connect_timeout=5, socket_timeout=5, ssl=(parsed.scheme == "rediss"))
        if r.ping():
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            {"type": "redis_conn", "value": "redis://:TestPass124!@219.223.206.186:6380/0"}
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                if f["type"] == "redis_conn":
                    print(validate_redis_connection(f["value"]))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")