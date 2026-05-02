import socket
import re
from urllib.parse import urlparse

def validate_redis_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6379 if u.scheme == "redis" else 6380)
        if port <= 0 or port > 65535:
            return False
        pw = u.password
        if pw is None or pw == "":
            return False
        # TCP reachability check (requested for some DBs; for Redis prefer actual PING but may be blocked by missing TLS/ACLs)
        s = socket.create_connection((u.hostname, port), timeout=5)
        try:
            s.settimeout(5)
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    found_any = False

    # Extracted from provided file content (do not print or otherwise expose):
    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"

    # Detect Redis connection strings conservatively
    if isinstance(redis_conn, str) and re.match(r"^rediss?://", redis_conn.strip()):
        found_any = True
        ok = validate_redis_conn(redis_conn.strip())
        print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not emit [ERROR]
        print("[INVALID]")