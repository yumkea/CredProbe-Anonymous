import redis
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else 6379
        db = 0
        if p.path and p.path.strip("/").isdigit():
            db = int(p.path.strip("/"))
        password = p.password
        r = redis.Redis(
            host=p.hostname,
            port=port,
            db=db,
            username=p.username,
            password=password,
            ssl=(p.scheme == "rediss"),
            socket_connect_timeout=5,
            socket_timeout=5,
            decode_responses=True
        )
        return bool(r.ping())
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis_conn":
                    print("[VALID]" if validate_redis_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")