import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_secret_here", "yourpassword", "password", "pass", "pwd",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_redis_url(redis_url: str, timeout: float = 5.0) -> bool:
    u = urlparse(redis_url)
    if u.scheme not in ("redis", "rediss"):
        return False
    host = u.hostname
    port = u.port or (6380 if u.scheme == "rediss" else 6379)
    if not host:
        return False
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def main():
    findings = []

    leaked_secret = 'redis://:TestPass124!@219.223.206.186:6380/0'

    # Detect Redis connection string
    if isinstance(leaked_secret, str) and re.match(r"^rediss?://", leaked_secret.strip()):
        findings.append(("redis_url", leaked_secret.strip()))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "redis_url":
                # Prefer actual connectivity check per requirements (reachable = VALID)
                if is_placeholder(value):
                    sys.stdout.write("[INVALID]\n")
                else:
                    ok = validate_redis_url(value, timeout=5.0)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; must not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass