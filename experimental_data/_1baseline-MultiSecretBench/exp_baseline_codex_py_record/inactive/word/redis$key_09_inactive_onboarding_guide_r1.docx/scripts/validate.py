import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        password_present = p.password is not None and p.password != ""
        if not password_present:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_credential = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(("redis", redis_credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "redis":
                    print("[VALID]" if validate_redis_conn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")