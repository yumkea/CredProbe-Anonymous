import socket
from urllib.parse import urlparse

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            _ = s.recv(64)
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(validate_redis_conn(redis_uri))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")