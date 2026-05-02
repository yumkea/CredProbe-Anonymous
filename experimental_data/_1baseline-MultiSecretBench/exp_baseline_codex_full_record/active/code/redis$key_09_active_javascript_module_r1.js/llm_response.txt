import re
import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= port <= 65535):
            return False
        if p.path and p.path != "/" and not re.fullmatch(r"/\d+", p.path):
            return False

        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    try:
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"

        if leaked_secret:
            is_valid = validate_redis_connection_string(leaked_secret)
            findings.append("[VALID]" if is_valid else "[INVALID]")

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()