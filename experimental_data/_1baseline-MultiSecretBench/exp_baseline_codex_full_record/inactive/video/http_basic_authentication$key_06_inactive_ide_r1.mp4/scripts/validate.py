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
        port = p.port if p.port else (443 if p.scheme == "https" else 80)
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
        content = """
LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'
"""
        found = False

        basic_auth_urls = set(re.findall(r"https?://[^\s'\"<>]+:[^\s'\"<>]+@[^\s'\"<>]+", content))
        for u in basic_auth_urls:
            found = True
            if validate_basic_auth_url(u):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()