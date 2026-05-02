import base64
import re
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "changeit", "password", "pass", "passwd", "pwd",
    "yourpassword", "your_password", "yourpass", "your_pass",
    "yourkey", "your_key", "your_key_here", "yourapikey", "your_api_key", "your_api_key_here",
    "yourtoken", "your_token", "token", "secret", "apikey", "api_key",
    "todo", "tbd", "xxx", "example", "test"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x\*]{3,}", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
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
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False

        user = p.username
        pwd = p.password

        if is_placeholder(user) or is_placeholder(pwd):
            return False

        if len(user) < 1 or len(pwd) < 8:
            return False

        # Live check: TCP connectivity to host:port (auth usability cannot be verified without service endpoint)
        return tcp_reachable(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    leaked_url = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect HTTP Basic Auth URL (user:pass@host)
    if re.search(r"^(https?)://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+\b", leaked_url.strip()):
        found.append(("basic_auth_url", leaked_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, v in found:
        ok = False
        try:
            ok = validate_basic_auth_url(v)
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, output INVALID for the single detected item if any,
        # otherwise NOT_FOUND. Since we cannot safely know, output INVALID.
        print("[INVALID]")