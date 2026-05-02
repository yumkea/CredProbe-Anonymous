import socket
import re
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= port <= 65535):
            return False
        if p.path and not re.fullmatch(r"/\d+", p.path):
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        try:
            s.settimeout(5)
            s.sendall(b"PING\r\n")
            data = s.recv(64)
            return bool(data)
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass123!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print("[VALID]" if validate_redis_url(item) else "[INVALID]")
    except Exception:
        print("[INVALID]")