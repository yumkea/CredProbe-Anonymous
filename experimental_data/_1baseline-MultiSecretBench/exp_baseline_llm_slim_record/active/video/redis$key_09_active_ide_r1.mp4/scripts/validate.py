import socket
from urllib.parse import urlparse

LEAKED_SECRET = "redis://:TestPass123!@219.223.206.186:6380/0"

def validate_redis_conn_string(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((host, port))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def main():
    results = []

    # Found secret: Redis connection string
    try:
        ok = validate_redis_conn_string(LEAKED_SECRET, timeout=5.0)
        results.append("[VALID]" if ok else "[INVALID]")
    except Exception:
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
        # Must not raise; if something unexpected happens, output INVALID and exit 0
        print("[INVALID]")