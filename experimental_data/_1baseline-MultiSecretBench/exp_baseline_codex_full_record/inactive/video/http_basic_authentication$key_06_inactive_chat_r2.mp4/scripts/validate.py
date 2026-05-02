import socket
from urllib.parse import urlparse

def validate_basic_auth_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        finally:
            s.close()
    except Exception:
        return False

def main():
    try:
        findings = []
        basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
        findings.append(validate_basic_auth_url(basic_auth_url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()