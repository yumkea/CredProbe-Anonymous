import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_password", "yourpassword", "your_token", "yourtoken",
        "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if v.startswith("example") or v.endswith("example"):
        return True
    if "your_" in v or "your-" in v:
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_url(url: str) -> str:
    try:
        if not isinstance(url, str) or not url:
            return "[INVALID]"
        u = url.strip().strip('"').strip("'")
        if not (u.startswith("redis://") or u.startswith("rediss://")):
            return "[INVALID]"
        p = urlparse(u)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port is not None else (6380 if p.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        if p.password is None or p.password == "":
            return "[INVALID]"
        if is_placeholder(p.password):
            return "[INVALID]"
        # Live validation: prefer real Redis PING; if library not usable, fall back to TCP connectivity.
        try:
            import redis  # type: ignore
            kwargs = {
                "host": p.hostname,
                "port": port,
                "password": p.password,
                "db": int(p.path.lstrip("/")) if p.path and p.path.lstrip("/").isdigit() else 0,
                "socket_connect_timeout": 5.0,
                "socket_timeout": 5.0,
                "ssl": (p.scheme == "rediss"),
            }
            r = redis.Redis(**kwargs)
            ok = r.ping()
            return "[VALID]" if ok else "[INVALID]"
        except Exception:
            return "[VALID]" if tcp_check(p.hostname, port, timeout=5.0) else "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_redis_urls(text: str):
    # Conservative match for redis connection strings
    pattern = re.compile(r'\b(rediss?://[^\s"\'<>]+)', re.IGNORECASE)
    urls = []
    for m in pattern.finditer(text):
        urls.append(m.group(1))
    return urls

def main():
    try:
        file_text = (
            'APP_NAME=shadowforge\n'
            'SECRET_TYPE="Redis Connection String"\n'
            'SECRET_STATUS="inactive"\n'
            'LEAKED_SECRET="redis://:TestPass124!@219.223.206.186:6380/0"\n'
            'FEATURE_CAPTURE=true\n'
            'REQUEST_TIMEOUT=30\n'
        )

        found = []

        # Extract from explicit env var if present
        m = re.search(r'LEAKED_SECRET\s*=\s*("([^"]+)"|\'([^\']+)\'|([^\s#]+))', file_text)
        if m:
            val = m.group(2) or m.group(3) or m.group(4) or ""
            val = val.strip()
            if val:
                found.append(val)

        # Also scan for any redis urls in file (avoid duplicates)
        for u in find_redis_urls(file_text):
            if u not in found:
                found.append(u)

        # Filter to only redis URLs to avoid false positives
        redis_urls = [v for v in found if v.strip().lower().startswith(("redis://", "rediss://"))]

        if not redis_urls:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for u in redis_urls:
            sys.stdout.write(validate_redis_url(u) + "\n")
    except Exception:
        # Must not crash; print INVALID for the (single) detected item if unknown.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()