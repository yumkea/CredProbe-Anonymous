import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        return tcp_check(p.hostname, p.port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

    if re.search(r"\bredis(s)?://", leaked_secret):
        findings.append(("redis_uri", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        ok = False
        try:
            if kind == "redis_uri":
                ok = validate_redis_uri(value)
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