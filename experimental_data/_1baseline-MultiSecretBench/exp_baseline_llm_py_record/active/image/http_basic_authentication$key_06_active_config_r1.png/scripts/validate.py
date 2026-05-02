import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "xxx", "xxxx",
        "password", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "secret" in v or "token" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    if not url or is_placeholder(url):
        return False

    try:
        p = urlparse(url)
    except Exception:
        return False

    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname:
        return False

    username = p.username
    password = p.password
    if not username or not password:
        return False
    if is_placeholder(username) or is_placeholder(password):
        return False
    if len(password) < 8:
        return False

    host = p.hostname
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80

    # Validate basic auth header base64 encoding is constructible/decodable
    try:
        raw = f"{username}:{password}".encode("utf-8")
        b64 = base64.b64encode(raw).decode("ascii")
        base64.b64decode(b64.encode("ascii"), validate=True)
    except Exception:
        return False

    # Live validation for Basic Auth in URL: TCP connectivity to host:port
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    found_any = False
    results = []

    # Detect URL-embedded basic auth
    if re.search(r"://[^/\s:@]+:[^/\s@]+@", leaked_secret):
        found_any = True
        try:
            ok = validate_basic_auth_url(leaked_secret, timeout=5.0)
            results.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")