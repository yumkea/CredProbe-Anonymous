import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return False
        host = p.hostname
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        if not host:
            return False
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    findings = []
    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(validate_redis_connection_string(redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")