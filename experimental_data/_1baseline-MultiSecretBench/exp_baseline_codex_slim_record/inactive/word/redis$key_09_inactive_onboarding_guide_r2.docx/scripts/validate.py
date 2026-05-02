import socket
from urllib.parse import urlparse

def validate_redis_connection_string(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not parsed.hostname:
            return "[INVALID]"
        port = parsed.port if parsed.port else (6380 if parsed.scheme == "rediss" else 6379)
        if port <= 0 or port > 65535:
            return "[INVALID]"
        try:
            s = socket.create_connection((parsed.hostname, port), timeout=5)
            s.close()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        findings = []
        redis_credential = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_connection_string(redis_credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                if f in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(f)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()