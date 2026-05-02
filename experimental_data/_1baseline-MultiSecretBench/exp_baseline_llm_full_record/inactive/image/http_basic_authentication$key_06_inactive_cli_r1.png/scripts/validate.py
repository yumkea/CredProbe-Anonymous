import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_api_key", "your_token",
        "your_password", "password", "passwd", "pwd", "secret", "token", "key",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your_api_key_here", "your_token_here", "your_password_here"]):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    try:
        if not url or is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or not p.port:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.username) < 1 or len(p.password) < 1:
            return "[INVALID]"
        # Live-ish validation per spec for Basic Auth URL: check host:port reachable
        reachable = tcp_connect(p.hostname, int(p.port), timeout=5.0)
        return "[VALID]" if reachable else "[INVALID]"
    except Exception:
        return "[INVALID]"

def find_secrets(text: str):
    found = []

    # HTTP Basic Auth URL with user:pass@host:port
    # Prefer explicit LEAKED_SECRET_VALUE line
    m = re.search(r"(?mi)^\s*LEAKED_SECRET_VALUE\s*=\s*(https?://[^\s]+)\s*$", text)
    if m:
        found.append(("basic_auth_url", m.group(1).strip()))
    else:
        # Generic scan for basic auth URL
        for mm in re.finditer(r"https?://[^/\s:@]+:[^/\s@]+@(?:\[[0-9a-fA-F:]+\]|[^/\s:]+)(?::\d{2,5})?", text):
            found.append(("basic_auth_url", mm.group(0).strip()))

    return found

def main():
    try:
        FILE_TEXT = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=http://testuser:TestPass124!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
        items = find_secrets(FILE_TEXT)
        if not items:
            print("[NOT_FOUND]")
            return

        for typ, val in items:
            if typ == "basic_auth_url":
                print(validate_basic_auth_url(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()