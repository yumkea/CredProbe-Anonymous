import redis
from urllib.parse import urlparse

def validate_redis_conn(redis_url: str) -> bool:
    try:
        parsed = urlparse(redis_url)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname or parsed.port is None:
            return False
        client = redis.Redis.from_url(redis_url, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        return client.ping() is True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "redis://:TestPass123!@219.223.206.186:6380/0"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_redis_conn(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")