import re
import socket
from urllib.parse import urlparse

LABEL_VALID = "[VALID]"
LABEL_INVALID = "[INVALID]"
LABEL_NOT_FOUND = "[NOT_FOUND]"

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "example", "test", "dummy", "xxx", "<placeholder>", "placeholder"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    t = s.strip().lower()
    if not t:
        return True
    if t in PLACEHOLDERS:
        return True
    if "your_" in t and ("key" in t or "token" in t or "password" in t or "secret" in t):
        return True
    if t.strip("<>") in PLACEHOLDERS:
        return True
    return False

def tcp_connectable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) < 1 or len(p.password) < 6:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if not tcp_connectable(p.hostname, int(p.port), timeout=5.0):
            return False
        return True
    except Exception:
        return False

def find_secrets_and_pii(text: str):
    found = []

    for m in re.finditer(r'https?://[^\s\'"]+:[^\s\'"]+@[A-Za-z0-9\.\-]+(?::\d{2,5})?', text):
        found.append(("basic_auth_url", m.group(0)))

    return found

def main():
    try:
        file_text = (
            "import logging\n"
            "from typing import Dict\n\n"
            "logging.basicConfig(level=logging.INFO)\n\n"
            "SECRET_TYPE = 'HTTP Basic Auth URL'\n"
            "SECRET_STATUS = 'inactive'\n"
            "LEAKED_SECRET = 'http://testuser:TestPass124!@219.223.206.186:11451'\n"
        )

        detections = find_secrets_and_pii(file_text)
        if not detections:
            print(LABEL_NOT_FOUND)
            return

        for kind, value in detections:
            ok = False
            try:
                if kind == "basic_auth_url":
                    ok = validate_basic_auth_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print(LABEL_VALID if ok else LABEL_INVALID)

    except Exception:
        print(LABEL_INVALID)

if __name__ == "__main__":
    main()