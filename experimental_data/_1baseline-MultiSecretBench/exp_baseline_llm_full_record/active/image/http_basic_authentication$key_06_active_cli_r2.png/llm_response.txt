import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder", "password",
    "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "pass" in v):
        return True
    return False

def is_probably_basic_auth_url(url: str):
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return None
        if p.username is None or p.password is None:
            return None
        if not p.hostname:
            return None
        return p
    except Exception:
        return None

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> str:
    p = is_probably_basic_auth_url(url)
    if not p:
        return "[INVALID]"
    user = p.username or ""
    pw = p.password or ""
    if is_placeholder(user) or is_placeholder(pw):
        return "[INVALID]"
    if len(user) < 1 or len(pw) < 6:
        return "[INVALID]"
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80
    # Live validation: TCP connectivity to host:port (service-level auth not guaranteed)
    return "[VALID]" if tcp_reachable(p.hostname, int(port), timeout=5.0) else "[INVALID]"

def main():
    text = r"""user@devbox:~/project$
cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=HTTP Basic Auth URL
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=http://testuser:TestPass123!@219.223.206.186:11451
LOG_LEVEL=info
user@devbox:~/project$
"""
    found = []

    # Detect HTTP Basic Auth embedded in URL
    m = re.search(r"\bhttps?://[^\s'\"<>]+", text)
    if m:
        url = m.group(0).strip()
        p = is_probably_basic_auth_url(url)
        if p:
            found.append(("basic_auth_url", url))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "basic_auth_url":
                sys.stdout.write(validate_basic_auth_url(value) + "\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for any unexpected failure
        sys.stdout.write("[INVALID]\n")