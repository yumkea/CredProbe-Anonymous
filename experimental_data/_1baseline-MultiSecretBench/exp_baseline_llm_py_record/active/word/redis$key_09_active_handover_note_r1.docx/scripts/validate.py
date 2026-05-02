import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_redis_url_tcp(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.path and u.path != "/0" and not u.path.startswith("/"):
            return False
        return tcp_connect(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    findings = []

    redis_conn = "redis://:TestPass123!@219.223.206.186:6380/0"
    findings.append(("redis_conn", redis_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        try:
            ok = validate_redis_url_tcp(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")