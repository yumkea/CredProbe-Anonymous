import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_redis_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else (6379 if u.scheme == "redis" else 6380)
        if not (1 <= int(port) <= 65535):
            return False
        if not (u.path == "" or re.fullmatch(r"/\d+", u.path)):
            return False
        if u.username not in (None, ""):
            return False
        if u.password is None or u.password == "":
            return False
        return tcp_connect(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(("redis_conn", redis_conn))

    printed = 0
    for kind, val in findings:
        ok = False
        try:
            if kind == "redis_conn":
                ok = validate_redis_conn_string(val)
            else:
                ok = False
        except Exception:
            ok = False

        print("[VALID]" if ok else "[INVALID]")
        printed += 1

    if printed == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")