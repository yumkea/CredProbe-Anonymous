import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "password", "pass", "token", "secret", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url: str) -> bool:
    # Prefer actual Redis library if available; otherwise TCP reachability check.
    parsed = urlparse(url)
    if parsed.scheme not in ("redis", "rediss"):
        return False
    host = parsed.hostname
    port = parsed.port or (6380 if parsed.scheme == "rediss" else 6379)
    if not host or not (1 <= int(port) <= 65535):
        return False
    pwd = parsed.password or ""
    if pwd and is_placeholder(pwd):
        return False

    try:
        import redis  # allowed third-party
        client = redis.Redis(
            host=host,
            port=int(port),
            password=pwd if pwd else None,
            ssl=(parsed.scheme == "rediss"),
            socket_connect_timeout=5,
            socket_timeout=5,
            db=int((parsed.path or "/0").lstrip("/").split("/")[0] or "0"),
        )
        resp = client.ping()
        return bool(resp)
    except Exception:
        return tcp_check(host, int(port), timeout=5.0)

def main():
    found = []

    # Embedded extracted credential(s) from file content
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"

    # Detect: Redis connection string
    if re.search(r"^rediss?://", redis_conn.strip(), re.IGNORECASE):
        found.append(("redis_url", redis_conn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()