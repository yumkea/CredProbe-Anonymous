import re
import sys
from urllib.parse import urlparse, unquote

def validate_redis_uri(uri: str) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if port is None or not (1 <= int(port) <= 65535):
            return False
        # For redis URI, password may be in u.password; username generally absent
        pwd = u.password if u.password is not None else ""
        if len(pwd) < 1:
            return False
        # DB index path like /0
        if u.path and u.path != "/":
            if not re.fullmatch(r"/\d+", u.path):
                return False
        return True
    except Exception:
        return False

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in ("", "null", "none"):
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key_here",
        "your-token-here", "your_token_here", "todo", "tbd", "example", "test",
        "<placeholder>", "placeholder", "xxxx", "xxx", "redacted"
    ]
    return any(p in v for p in placeholders)

def main():
    try:
        found = []

        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        # Treat as a database secret; validate format and non-placeholder password
        if redis_conn and not is_placeholder(redis_conn):
            ok = validate_redis_uri(redis_conn)
            found.append(ok)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; on unexpected error, conservatively mark detected items invalid,
        # or NOT_FOUND if none were detected before error.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()