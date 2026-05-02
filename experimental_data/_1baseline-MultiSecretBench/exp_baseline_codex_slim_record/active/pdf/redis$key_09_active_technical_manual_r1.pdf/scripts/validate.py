import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        if not parsed.hostname:
            return False
        port = parsed.port if parsed.port else (6380 if parsed.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((parsed.hostname, port), timeout=5):
            return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0")
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "redis_conn":
                    print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")