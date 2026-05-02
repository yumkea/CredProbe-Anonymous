import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        db_path = p.path or ""
        if db_path and db_path != "/" and not db_path.lstrip("/").isdigit():
            return "[INVALID]"
        try:
            s = socket.create_connection((p.hostname, port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_connection_string(leaked_secret))
        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")