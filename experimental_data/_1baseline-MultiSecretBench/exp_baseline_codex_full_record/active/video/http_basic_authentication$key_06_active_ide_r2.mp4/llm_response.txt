import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("http://testuser:TestPass123!@219.223.206.186:11451", "basic_auth_url"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for value, kind in findings:
                if kind == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")