import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        auth_cmd = f"*2\r\n$4\r\nAUTH\r\n${len(p.password)}\r\n{p.password}\r\n".encode("utf-8")
        s.sendall(auth_cmd)
        r1 = s.recv(4096)
        if not (r1.startswith(b"+OK") or b"NOAUTH" in r1 or b"ERR" in r1):
            s.close()
            return False
        ping_cmd = b"*1\r\n$4\r\nPING\r\n"
        s.sendall(ping_cmd)
        r2 = s.recv(4096)
        s.close()
        if b"+PONG" in r2:
            return True
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass123!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                ok = validate_redis_conn(f)
                if ok:
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")