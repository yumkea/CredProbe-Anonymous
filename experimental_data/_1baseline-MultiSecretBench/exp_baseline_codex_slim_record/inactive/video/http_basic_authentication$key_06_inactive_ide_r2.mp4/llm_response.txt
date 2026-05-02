import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if len(p.username.strip()) == 0 or len(p.password.strip()) == 0:
            return "[INVALID]"
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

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
                    print(validate_basic_auth_url(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")