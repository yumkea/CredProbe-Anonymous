import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_redis_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname:
            return False
        port = u.port or (6380 if u.scheme == "rediss" else 6379)
        # TCP connectivity check only (no redis protocol auth required by spec)
        s = socket.create_connection((u.hostname, port), timeout=timeout)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        findings = []

        # Extracted from file content
        redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"

        # Detect Redis connection string
        if isinstance(redis_conn, str) and redis_conn.strip().startswith(("redis://", "rediss://")):
            findings.append(("redis_conn", redis_conn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            try:
                if kind == "redis_conn":
                    # Basic sanity checks
                    if is_placeholder(val) or len(val.strip()) < 10:
                        sys.stdout.write("[INVALID]\n")
                        continue
                    ok = validate_redis_conn(val, timeout=5.0)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; always exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()