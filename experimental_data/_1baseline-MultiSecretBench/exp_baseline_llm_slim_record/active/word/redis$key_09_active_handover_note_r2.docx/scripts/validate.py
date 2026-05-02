import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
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

def validate_redis_url(url):
    try:
        u = urlparse(url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username not in (None, "", "default"):
            return False
        if u.password is None or u.password == "":
            return False
        if not re.fullmatch(r"/\d+", u.path or ""):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        redis_url = "redis://:TestPass123!@219.223.206.186:6380/0"

        if validate_redis_url(redis_url):
            findings.append(("redis_url", redis_url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, url in findings:
            try:
                u = urlparse(url)
                ok = tcp_check(u.hostname, u.port, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()