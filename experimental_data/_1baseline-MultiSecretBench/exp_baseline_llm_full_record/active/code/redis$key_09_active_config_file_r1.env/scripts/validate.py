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
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        host = u.hostname
        port = u.port or (6379 if u.scheme == "redis" else 6380)
        if not host or port <= 0 or port > 65535:
            return False
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    text = """APP_NAME=shadowforge
SECRET_TYPE="Redis Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="redis://:TestPass123!@219.223.206.186:6380/0"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        redis_conn = m.group(1).strip()
        findings.append(("redis_url", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_url":
                ok = validate_redis_url(value)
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