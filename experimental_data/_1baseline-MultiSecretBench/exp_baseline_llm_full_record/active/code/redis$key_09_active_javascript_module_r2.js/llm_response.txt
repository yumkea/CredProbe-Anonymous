import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username not in (None, ""):
            return False
        if p.password in (None, ""):
            return False
        if not re.fullmatch(r"/\d+", p.path or ""):
            return False
        # Live check per requirements for DB category: TCP connectivity is acceptable minimal live validation
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []
    leakedSecret = "redis://:TestPass123!@219.223.206.186:6380/0"

    # Detect Redis connection string
    if re.search(r"\bredis(?:s)?://", leakedSecret):
        findings.append(("redis_url", leakedSecret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")