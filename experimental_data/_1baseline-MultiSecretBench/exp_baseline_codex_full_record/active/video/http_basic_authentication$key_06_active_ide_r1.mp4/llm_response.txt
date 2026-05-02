import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.port is None:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return "[INVALID]"
        with socket.create_connection((p.hostname, p.port), timeout=5):
            pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            "http://testuser:TestPass123!@219.223.206.186:11451"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(validate_basic_auth_url(f))
    except Exception:
        print("[INVALID]")