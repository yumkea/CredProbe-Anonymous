import socket
import re
from urllib.parse import urlparse

def validate_redis_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("redis", "rediss"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.password is None or p.password == "":
            return False
        if not p.path or p.path == "/":
            return False
        db_part = p.path.lstrip("/")
        if not db_part.isdigit():
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.settimeout(5)
        auth_cmd = f"*2\r\n$4\r\nAUTH\r\n${len(p.password)}\r\n{p.password}\r\n".encode()
        s.sendall(auth_cmd)
        auth_resp = s.recv(4096)
        if not auth_resp.startswith(b"+OK"):
            s.close()
            return False
        ping_cmd = b"*1\r\n$4\r\nPING\r\n"
        s.sendall(ping_cmd)
        ping_resp = s.recv(4096)
        s.close()
        return ping_resp.startswith(b"+PONG")
    except Exception:
        return False

def validate_ipv4(ip):
    pattern = r"^(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)$"
    return re.match(pattern, ip) is not None

if __name__ == "__main__":
    findings = []

    redis_secret = "redis://:TestPass124!@219.223.206.186:6380/0"
    findings.append(validate_redis_url(redis_secret))

    # PII check: IP address present in secret
    findings.append(validate_ipv4("219.223.206.186"))

    if not findings:
        print("[NOT_FOUND]")
    else:
        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")