import socket
from urllib.parse import urlparse

def validate_redis_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("redis", "rediss"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port or (6380 if p.scheme == "rediss" else 6379)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    redis_uri = "redis://:TestPass123!@219.223.206.186:6380/0"
    if redis_uri:
        findings.append(validate_redis_conn(redis_uri))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for r in findings:
            if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                r = "[INVALID]"
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")