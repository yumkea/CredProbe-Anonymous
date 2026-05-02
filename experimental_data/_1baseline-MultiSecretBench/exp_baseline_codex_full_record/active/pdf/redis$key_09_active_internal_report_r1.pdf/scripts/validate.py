import socket
from urllib.parse import urlparse

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        try:
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            s.settimeout(5)
            data = s.recv(1024)
            if data and (b"PONG" in data or b"+OK" in data or b"-NOAUTH" in data or b"-WRONGPASS" in data):
                return True
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass123!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print("[VALID]" if validate_redis_conn(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")