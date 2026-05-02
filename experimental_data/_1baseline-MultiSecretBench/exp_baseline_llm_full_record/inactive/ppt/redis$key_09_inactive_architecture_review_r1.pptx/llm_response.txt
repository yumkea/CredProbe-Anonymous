import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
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
        # Light format checks: password present if indicated by ":pass@"
        # urlparse puts password in p.password if present
        if p.password is None or len(p.password) == 0:
            return False
        if p.path and not re.fullmatch(r"/\d+", p.path):
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
    if redis_conn:
        ok = False
        try:
            ok = validate_redis_url(redis_conn)
        except Exception:
            ok = False
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if something unexpected happens
        print("[INVALID]")