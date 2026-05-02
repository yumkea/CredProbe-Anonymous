import socket
from urllib.parse import urlparse

def validate_redis_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port if p.port else (6380 if p.scheme == "rediss" else 6379)
        timeout = 5
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        redis_credential = "redis://:TestPass124!@219.223.206.186:6380/0"
        findings.append(validate_redis_conn(redis_credential))

        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")