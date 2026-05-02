import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourpassword", "your_password", "password", "pass", "secret", "token",
        "example", "test", "todo", "tbd", "xxx", "<placeholder>", "placeholder",
        "redacted", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "replace" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn(conn: str) -> str:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not u.hostname or u.port is None:
            return "[INVALID]"
        pwd = u.password
        if pwd is None or pwd == "":
            return "[INVALID]"
        if is_placeholder(pwd) or len(pwd) < 8:
            return "[INVALID]"

        # Prefer actual Redis PING if library available; otherwise TCP reachability.
        try:
            import redis  # allowed
            client = redis.Redis(
                host=u.hostname,
                port=u.port,
                password=pwd,
                db=int((u.path or "/0").lstrip("/").split("/")[0] or "0"),
                socket_connect_timeout=5,
                socket_timeout=5,
                ssl=(u.scheme == "rediss"),
            )
            try:
                ok = client.ping()
                return "[VALID]" if ok else "[INVALID]"
            except Exception:
                return "[INVALID]"
        except Exception:
            return "[VALID]" if tcp_check(u.hostname, int(u.port), timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    # Detect and validate redis connection string
    if re.search(r"\bredis(s)?://", redis_conn):
        findings.append(validate_redis_conn(redis_conn))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                r = "[INVALID]"
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for safety.
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)