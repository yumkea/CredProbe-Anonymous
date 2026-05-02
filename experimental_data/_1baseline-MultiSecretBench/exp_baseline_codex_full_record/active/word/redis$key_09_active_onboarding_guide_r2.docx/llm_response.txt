import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return False
        host = parsed.hostname
        port = parsed.port if parsed.port is not None else (6380 if parsed.scheme == "rediss" else 6379)
        if not host or not isinstance(port, int):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("redis_connection_string", "redis://:TestPass123!@219.223.206.186:6380/0"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis_connection_string":
                    print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")