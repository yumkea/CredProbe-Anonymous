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
        if port <= 0 or port > 65535:
            return False
        s = socket.create_connection((parsed.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("redis_conn", "redis://:TestPass124!@219.223.206.186:6380/0")
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis_conn":
                    ok = validate_redis_connection_string(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")