import re
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "sample", "placeholder", "<placeholder>", "xxxx", "xxx", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or p.port is None:
        return False
    if p.username is None or p.password is None:
        return False
    if len(p.username) == 0 or len(p.password) == 0:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    # Basic sanity: ensure host is connectable (no auth attempt possible without endpoint semantics)
    try:
        with socket.create_connection((p.hostname, int(p.port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    found = 0
    outputs = []

    # Extracted from provided file content
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect & validate
    if basic_auth_url and re.search(r"://[^/\s]+:[^@\s]+@[^/\s]+", basic_auth_url):
        found += 1
        try:
            outputs.append("[VALID]" if validate_basic_auth_url(basic_auth_url) else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If nothing was found, still must output NOT_FOUND; but we can't reliably know here.
        print("[INVALID]")