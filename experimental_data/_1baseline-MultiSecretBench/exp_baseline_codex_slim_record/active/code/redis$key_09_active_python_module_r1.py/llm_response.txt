import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> str:
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        if parsed.port is None:
            return "[INVALID]"
        if parsed.password is None or parsed.password == "":
            return "[INVALID]"

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, parsed.port))
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "redis_conn":
                    print(validate_redis_connection_string(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")