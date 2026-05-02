import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
        found = [("redis_conn", leaked_secret)]

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "redis_conn":
                print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()