import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port is not None else (6380 if u.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return False
        if u.password is None or u.password == "":
            return False
        return tcp_check(u.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(("redis_conn", redis_uri))

    if not findings:
        print("[NOT_FOUND]")
        return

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

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")