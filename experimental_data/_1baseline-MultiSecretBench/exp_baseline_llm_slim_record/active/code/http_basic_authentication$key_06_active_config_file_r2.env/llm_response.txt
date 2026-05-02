import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x*._-]+", v or ""):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False
        if len(u.password) < 6:
            return False

        port = u.port
        if port is None:
            port = 443 if u.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False

        with socket.create_connection((u.hostname, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"
    # Detect URL-embedded Basic Auth
    if re.search(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^/\s:@]+:[^/\s@]+@[^/\s]+", leaked_secret.strip()):
        ok = validate_basic_auth_url(leaked_secret, timeout=5.0)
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