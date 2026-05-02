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
        host = p.hostname
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """
LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'
"""
        urls = re.findall(r"http[s]?://[^\\s'\"<>]+", content)
        findings = []
        for u in urls:
            p = urlparse(u)
            if p.username is not None and p.password is not None:
                findings.append(u)

        if not findings:
            print("[NOT_FOUND]")
            return

        for secret in findings:
            if validate_basic_auth_url(secret):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()