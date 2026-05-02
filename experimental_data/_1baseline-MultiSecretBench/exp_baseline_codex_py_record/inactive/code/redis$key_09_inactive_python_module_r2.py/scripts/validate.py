import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        if p.port is None:
            return False
        if p.password is None or p.password == "":
            return False
        if p.path and p.path != "/":
            db_part = p.path.lstrip("/")
            if db_part and not db_part.isdigit():
                return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        found = ["redis://:TestPass124!@219.223.206.186:6380/0"]
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                print("[VALID]" if validate_redis_connection_string(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")