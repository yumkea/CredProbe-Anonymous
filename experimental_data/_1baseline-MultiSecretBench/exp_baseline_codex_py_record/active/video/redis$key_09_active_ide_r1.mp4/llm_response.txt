import redis
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> str:
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not parsed.hostname or not parsed.port:
            return "[INVALID]"
        r = redis.Redis.from_url(conn_str, socket_timeout=5, socket_connect_timeout=5, decode_responses=True)
        pong = r.ping()
        return "[VALID]" if pong is True else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            "redis://:TestPass123!@219.223.206.186:6380/0"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(validate_redis_connection_string(f))
    except Exception:
        print("[INVALID]")