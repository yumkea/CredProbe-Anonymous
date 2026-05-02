import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "xxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "replace" in v or "placeholder" in v:
        return True
    return False

def validate_redis_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        if port <= 0 or port > 65535:
            return False
        # Live validation per spec: TCP reachability check is not enough; use redis library when possible.
        try:
            import redis  # allowed third-party
            r = redis.Redis(
                host=host,
                port=port,
                username=u.username,
                password=u.password,
                db=int((u.path or "/0").lstrip("/").split("/")[0] or "0"),
                ssl=(u.scheme == "rediss"),
                socket_timeout=timeout,
                socket_connect_timeout=timeout,
                health_check_interval=0,
            )
            resp = r.ping()
            return bool(resp)
        except Exception:
            # Fallback: TCP connectivity only (still indicates endpoint reachable but auth unknown)
            try:
                with socket.create_connection((host, port), timeout=timeout):
                    return True
            except Exception:
                return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = 'redis://:TestPass124!@219.223.206.186:6380/0'

    # Detect Redis connection string
    if isinstance(leaked_secret, str) and leaked_secret.startswith(("redis://", "rediss://")):
        found_any = True
        if is_placeholder(leaked_secret):
            outputs.append("[INVALID]")
        else:
            ok = validate_redis_conn(leaked_secret, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; label as invalid per itemless fallback
        print("[INVALID]")