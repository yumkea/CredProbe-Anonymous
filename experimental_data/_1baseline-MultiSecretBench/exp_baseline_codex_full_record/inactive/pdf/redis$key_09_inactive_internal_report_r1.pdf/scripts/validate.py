import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"*1\r\n$4\r\nPING\r\n")
            resp = s.recv(64)
            return bool(resp)
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass124!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for v in findings:
                ok = validate_redis_conn(v)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")