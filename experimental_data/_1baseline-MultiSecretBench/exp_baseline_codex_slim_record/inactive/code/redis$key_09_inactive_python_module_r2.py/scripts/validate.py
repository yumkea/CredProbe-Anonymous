import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn: str) -> str:
    try:
        p = urlparse(conn)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        try:
            with socket.create_connection((p.hostname, port), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        found = []
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        found.append(validate_redis_connection_string(leaked_secret))

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in found:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")