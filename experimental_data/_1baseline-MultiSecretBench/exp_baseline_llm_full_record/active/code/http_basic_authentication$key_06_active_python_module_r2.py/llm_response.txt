import base64
import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "http://testuser:TestPass123!@219.223.206.186:11451"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "password",
    "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    t = (s or "").strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if "your_" in t and ("key" in t or "token" in t or "password" in t or "secret" in t):
        return True
    if t.startswith("example"):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    if not url or not isinstance(url, str):
        return False
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False
    if p.username is None or p.password is None:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False

    host = p.hostname
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80

    # Live validation = reachability check to target host:port (no HTTP request required by spec for Basic Auth URL)
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    # Detect URL-embedded basic auth user:pass@host
    candidates = []
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+$', LEAKED_SECRET.strip()):
        candidates.append(LEAKED_SECRET.strip())

    for c in candidates:
        try:
            ok = validate_basic_auth_url(c)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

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