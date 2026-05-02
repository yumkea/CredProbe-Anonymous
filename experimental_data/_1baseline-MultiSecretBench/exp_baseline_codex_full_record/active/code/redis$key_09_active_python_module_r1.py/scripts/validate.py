import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if p.password is None or p.password == "":
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
        results.append(validate_redis_conn(leaked_secret))
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print("[INVALID]")
            else:
                print(r)