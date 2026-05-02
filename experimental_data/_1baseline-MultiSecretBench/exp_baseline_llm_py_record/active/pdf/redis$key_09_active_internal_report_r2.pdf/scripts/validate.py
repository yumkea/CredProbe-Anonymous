import socket
import sys
import re
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_conn_string(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username not in (None, ""):
            return False
        if p.password in (None, ""):
            return False
        path = p.path or ""
        if not re.fullmatch(r"/\d+", path):
            return False
        if not (1 <= int(p.port) <= 65535):
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        findings = []
        redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(("redis_conn", redis_uri))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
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
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()