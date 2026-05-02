import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd", "fixme",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "xxxx",
        "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        # Basic sanity on password if present
        if u.password is not None:
            if len(u.password) < 1 or is_placeholder(u.password):
                return False
        # Live validation: TCP reachability (per constraints, no redis client required)
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    found_any = False

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if redis_conn:
        found_any = True
        try:
            ok = validate_redis_conn_string(redis_conn)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID rather than ERROR
        print("[INVALID]")