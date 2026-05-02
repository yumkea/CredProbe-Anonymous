import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "password", "secret"
    }
    if v in placeholders:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def validate_redis_connection_string(conn: str) -> bool:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= port <= 65535):
            return False
        if p.password is None or len(p.password) == 0:
            return False
        if is_placeholder(p.password):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    results = []
    text = "Credential: redis://:TestPass124!@219.223.206.186:6380/0"
    redis_matches = re.findall(r'(redis(?:s)?://[^\s\'"]+)', text, flags=re.IGNORECASE)
    for conn in redis_matches:
        if validate_redis_connection_string(conn):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")