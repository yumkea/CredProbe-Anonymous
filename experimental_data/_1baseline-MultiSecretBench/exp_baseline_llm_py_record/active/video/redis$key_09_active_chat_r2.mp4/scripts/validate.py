import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username not in (None, ""):
            return False
        if u.password in (None, ""):
            return False
        # Basic sanity on DB index path: /0 or empty
        if u.path not in ("", "/0", "/1", "/2", "/3", "/4", "/5", "/6", "/7", "/8", "/9"):
            if not re.fullmatch(r"/\d{1,3}", u.path or ""):
                return False

        # Live validation: TCP connectivity only (as required by constraints/available libs guidance)
        # Prefer connecting to the declared port.
        return tcp_check(u.hostname, u.port, timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []

        # Extracted from provided file content
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis_conn_string", redis_conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            try:
                ok = validate_redis_conn_string(val)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not raise; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()