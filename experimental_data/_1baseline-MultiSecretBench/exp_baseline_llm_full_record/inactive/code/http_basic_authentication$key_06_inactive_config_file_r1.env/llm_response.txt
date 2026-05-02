import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "example", "test", "<placeholder>", "placeholder",
        "password", "pass", "secret", "token", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your " in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
    try:
        if not isinstance(url, str) or not url.strip():
            return "[INVALID]"
        if is_placeholder(url):
            return "[INVALID]"
        p = urlparse(url.strip().strip('"').strip("'"))
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        # Basic auth embedded
        if p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        # Port required for TCP check; if missing, assume default
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        # Live validation: TCP connect to host:port (reachability)
        try:
            with socket.create_connection((p.hostname, int(port)), timeout=timeout):
                return "[VALID]"
        except Exception:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found = []

    # Embedded extracted value(s) from provided file content
    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect Basic Auth URL embedded credentials
    if re.search(r'^\s*https?://[^/\s]+:[^@\s]+@', leaked_secret, re.IGNORECASE):
        found.append(("basic_auth_url", leaked_secret))

    if not found:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in found:
        if kind == "basic_auth_url":
            safe_print(validate_basic_auth_url(value))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for any unhandled error
        safe_print("[INVALID]")