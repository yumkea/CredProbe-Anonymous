import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "changeme", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders or s == ""

def validate_redis_connection_string(conn_str):
    try:
        if not conn_str.startswith(("redis://", "rediss://")):
            return False
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        if u.port is None:
            return False
        if u.password is None or u.password == "":
            return False
        if is_placeholder(u.password):
            return False
        # Live validation via TCP connectivity check with timeout
        s = socket.create_connection((u.hostname, u.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        found = 0
        leaked_secret = 'redis://:TestPass123!@219.223.206.186:6380/0'

        # Detect Redis connection string
        if re.search(r'^\s*redis(?:s)?://', leaked_secret):
            found += 1
            print("[VALID]" if validate_redis_connection_string(leaked_secret) else "[INVALID]")

        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")