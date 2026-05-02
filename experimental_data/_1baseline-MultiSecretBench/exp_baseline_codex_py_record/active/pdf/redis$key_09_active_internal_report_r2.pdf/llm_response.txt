import socket
from urllib.parse import urlparse

def validate_redis_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            s.settimeout(5)
            payload = f"*2\r\n$4\r\nAUTH\r\n${len(p.password)}\r\n{p.password}\r\n".encode()
            s.sendall(payload)
            resp = s.recv(1024)
            if b"+OK" in resp:
                return True
            if resp.startswith(b"-NOAUTH") or resp.startswith(b"-ERR") or resp.startswith(b"-WRONGPASS"):
                return False
            return False
        finally:
            s.close()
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