import socket
from urllib.parse import urlparse

def validate_redis_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        db = (p.path or "").lstrip("/")
        if db and not db.isdigit():
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        redis_credential = "redis://:TestPass123!@219.223.206.186:6380/0"
        findings.append(validate_redis_url(redis_credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")