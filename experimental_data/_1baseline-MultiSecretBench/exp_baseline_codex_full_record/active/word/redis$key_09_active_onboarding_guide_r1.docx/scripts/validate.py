import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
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

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass123!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                ok = validate_redis_connection_string(item)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")