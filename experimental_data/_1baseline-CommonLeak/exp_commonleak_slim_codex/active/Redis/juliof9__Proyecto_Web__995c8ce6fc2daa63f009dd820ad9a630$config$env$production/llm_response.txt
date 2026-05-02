import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "example", "example.com", "your_key_here", "changeme", "todo", "xxx",
        "fake", "test", "<placeholder>", "password", "user", "localhost"
    ]
    if any(p in s for p in placeholders):
        return True
    return False

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port or 6379
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def validate_email(email: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email or "") is not None

def main():
    findings = []

    redis_candidates = [
        "redis://:TestPass123!@219.223.206.186:6380/0",
        "redis://:TestPass123!@219.223.206.186:6380/0",
        "redis://user:password@localhost:6379/databasenumber",
        "redis://user:password@bigsquid.redistogo.com:9562/databasenumber",
    ]
    for r in redis_candidates:
        findings.append(("redis", r))

    pii_candidates = [
        ("email", "example"),
        ("domain", "https://example.com"),
        ("domain", "mg.example.com"),
    ]

    for kind, val in findings:
        try:
            if kind == "redis":
                if is_placeholder(val):
                    print("[INVALID]")
                else:
                    print("[VALID]" if validate_redis_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    for kind, val in pii_candidates:
        try:
            if kind == "email":
                print("[VALID]" if validate_email(val) else "[INVALID]")
            else:
                # Not outputting for non-target pii domain-only values
                pass
        except Exception:
            print("[INVALID]")

    if not findings and not any(k == "email" for k, _ in pii_candidates):
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")