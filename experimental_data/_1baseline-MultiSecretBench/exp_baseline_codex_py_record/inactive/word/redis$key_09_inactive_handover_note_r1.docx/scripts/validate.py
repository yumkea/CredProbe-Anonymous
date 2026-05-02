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
        with socket.create_connection((p.hostname, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []
        redis_conn = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_connection_string(redis_conn))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()