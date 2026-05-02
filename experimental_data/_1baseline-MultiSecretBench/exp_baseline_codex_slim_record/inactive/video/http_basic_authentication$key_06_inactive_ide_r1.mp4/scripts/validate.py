import re
import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, int(port)))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        if re.search(r"^https?://[^/\s:@]+:[^/\s:@]+@[^/\s:@]+(?::\d+)?(?:/.*)?$", leaked_secret):
            findings.append(("basic_auth_url", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "basic_auth_url":
                print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()