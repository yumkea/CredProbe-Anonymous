import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6379 if p.scheme == "redis" else 6380)
        try:
            with socket.create_connection((p.hostname, port), timeout=5):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "redis://:TestPass123!@219.223.206.186:6380/0"
        if leaked_secret:
            findings.append(validate_redis_connection_string(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")