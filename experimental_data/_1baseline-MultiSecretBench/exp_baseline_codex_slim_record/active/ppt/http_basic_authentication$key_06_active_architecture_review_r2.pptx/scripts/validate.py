import re
import socket
from urllib.parse import urlparse
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "your_api_key_here"
    }
    return s in placeholders or s.startswith("your_")

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 8:
            return False

        host = p.hostname
        port = p.port
        sock = socket.create_connection((host, port), timeout=5)
        sock.close()

        basic = f"{p.username}:{p.password}".encode("utf-8")
        b64 = base64.b64encode(basic).decode("ascii")
        if not re.fullmatch(r"[A-Za-z0-9+/=]+", b64):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("basic_auth_url", "http://testuser:TestPass123!@219.223.206.186:11451"),
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()