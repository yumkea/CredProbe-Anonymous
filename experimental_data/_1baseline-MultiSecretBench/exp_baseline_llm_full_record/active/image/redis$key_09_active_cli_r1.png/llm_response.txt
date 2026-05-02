import re
import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        if not host or not (1 <= int(port) <= 65535):
            return False
        # TCP connectivity check (as a live validation without requiring redis-py auth/ping)
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    bad = ["changeme", "change_me", "your_", "todo", "tbd", "example", "placeholder", "<", "xxx", "dummy", "testkey", "test_key"]
    return any(b in s2 for b in bad)

def main():
    findings = []

    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    if redis_uri and not is_placeholder(redis_uri):
        ok = validate_redis_conn(redis_uri, timeout=5.0)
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
        print("[INVALID]")