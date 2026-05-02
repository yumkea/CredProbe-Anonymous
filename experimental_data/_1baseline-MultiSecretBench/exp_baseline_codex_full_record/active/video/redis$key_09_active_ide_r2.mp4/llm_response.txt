import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme != "redis":
            return False
        if not parsed.hostname or not parsed.port:
            return False
        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked = "redis://:TestPass123!@219.223.206.186:6380/0"
        found = [leaked] if leaked else []
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                if validate_redis_connection_string(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")