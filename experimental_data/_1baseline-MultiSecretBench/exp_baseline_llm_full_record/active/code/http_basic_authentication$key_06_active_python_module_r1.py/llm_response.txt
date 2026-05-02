import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if not p.username or not p.password:
            return False
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if not re.fullmatch(r"[A-Za-z0-9._~-]{1,64}", p.username):
            return False
        if len(p.password) < 6:
            return False
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")