import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.username is None or p.password is None:
            return False
        if p.username.strip() == "" or p.password.strip() == "":
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            ("basic_auth_url", "http://testuser:TestPass124!@219.223.206.186:11451"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "basic_auth_url":
                    print("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")