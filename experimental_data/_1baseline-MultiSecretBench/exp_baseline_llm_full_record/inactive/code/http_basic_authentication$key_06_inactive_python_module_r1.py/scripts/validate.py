import re
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if v in {"", "changeme", "change_me", "password", "pass", "secret", "token", "apikey", "api_key", "xxx", "todo", "example", "test"}:
        return True
    if any(x in v for x in ["your_", "<placeholder", "placeholder", "sample_", "dummy_", "replace_me"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if not isinstance(url, str) or not url:
            return "[INVALID]"
        if is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if not p.username or not p.password:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if tcp_check(p.hostname, int(port), timeout=5):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    outputs = []
    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect & validate URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+:[^@\s]+@[^/\s]+', leaked_secret):
        outputs.append(validate_basic_auth_url(leaked_secret))

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")