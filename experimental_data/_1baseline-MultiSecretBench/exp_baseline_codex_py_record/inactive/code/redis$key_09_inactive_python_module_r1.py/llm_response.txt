import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        with socket.create_connection((p.hostname, port), timeout=5):
            return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_conn(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(r)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")