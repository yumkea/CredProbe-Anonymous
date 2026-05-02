import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        s.sendall(b"*1\r\n$4\r\nPING\r\n")
        data = s.recv(1024)
        s.close()
        if data.startswith(b"+PONG") or b"PONG" in data:
            return True
        if data.startswith(b"-NOAUTH") or b"NOAUTH" in data:
            # Server reachable, credential likely needed; still indicates live endpoint
            return True
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_credential = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_conn(redis_credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")