import socket
from urllib.parse import urlparse
import redis

def validate_redis_url(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname or not parsed.port:
            return False
        r = redis.Redis.from_url(url, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        return bool(r.ping())
    except Exception:
        return False

def validate_generic_secret(value):
    try:
        v = (value or "").strip()
        if not v:
            return False
        placeholders = {
            "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
            "example", "test", "password", "secret", "token", "apikey", "api_key"
        }
        if v.lower() in placeholders:
            return False
        return len(v) >= 8
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(validate_redis_url(redis_conn))

    # Also validate exposed password-like literal as generic secret
    findings.append(validate_generic_secret("TestPass124!"))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")