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

def validate_redis_url(redis_url):
    try:
        u = urlparse(redis_url)
        if u.scheme not in ("redis", "rediss"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username not in (None, ""):
            return False
        if u.password in (None, ""):
            return False
        if u.path in ("", "/"):
            db = 0
        else:
            p = u.path.lstrip("/")
            if not p.isdigit():
                return False
            db = int(p)
            if db < 0:
                return False
        # Live validation per constraints: TCP reachability check
        return tcp_check(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = [
        ("redis_connection_string", "redis://:TestPass124!@219.223.206.186:6380/0")
    ]

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "redis_connection_string":
                ok = validate_redis_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass