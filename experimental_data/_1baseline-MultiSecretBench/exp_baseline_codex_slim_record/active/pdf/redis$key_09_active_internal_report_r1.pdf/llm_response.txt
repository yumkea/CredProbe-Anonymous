import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            data = s.recv(64)
            if data and (b"+PONG" in data or b"-NOAUTH" in data or b"-ERR" in data):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    findings = ["redis://:TestPass123!@219.223.206.186:6380/0"]
    try:
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_redis_connection_string(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        for _ in findings if findings else [None]:
            print("[INVALID]")