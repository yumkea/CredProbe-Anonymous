import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url: str) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname:
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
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
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        leaked = "http://testuser:TestPass124!@219.223.206.186:11451"
        findings = [leaked]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                print(validate_basic_auth_url(item))
    except Exception:
        print("[INVALID]")