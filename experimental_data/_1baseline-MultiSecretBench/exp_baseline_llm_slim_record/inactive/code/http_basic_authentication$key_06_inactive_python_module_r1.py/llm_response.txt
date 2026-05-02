import re
import sys
import base64
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().lower()
    if not t:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_token", "your_password",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder",
        "example", "sample", "test_token", "testkey", "dummy"
    ]
    if t in placeholders:
        return True
    if "your_" in t or "replace" in t:
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False

        user = p.username
        pwd = p.password
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        if len(pwd) < 4:
            return False

        return tcp_connect(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    # Detect HTTP Basic Auth in URL form: scheme://user:pass@host:port
    url = LEAKED_SECRET.strip()
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s]+:[^@\s]+@', url):
        ok = validate_basic_auth_url(url)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)