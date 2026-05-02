import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "none", "null"
    }
    return s in placeholders or s == ""

def validate_redis_conn(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        if is_placeholder(conn):
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content_values = {
            "LEAKED_SECRET": "redis://:TestPass124!@219.223.206.186:6380/0",
            "SECRET_TYPE": "Redis Connection String",
            "SECRET_STATUS": "inactive"
        }

        results = []

        leaked = content_values.get("LEAKED_SECRET")
        if leaked and re.match(r"^rediss?://", leaked):
            results.append("[VALID]" if validate_redis_conn(leaked) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()