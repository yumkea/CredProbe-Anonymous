import base64
import json
import re
import socket
import sys
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxx", "example",
        "<placeholder>", "placeholder", "test_key", "sample"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "password" in v or "secret" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # Basic sanity checks: printable, reasonable length
        if len(p.username) < 1 or len(p.password) < 4:
            return False
        # Validate host (IPv4) if looks like IP
        host = p.hostname
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
            parts = host.split(".")
            if any(int(x) > 255 for x in parts):
                return False
        # Live check: TCP connectivity to host:port
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        with socket.create_connection((host, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    found = []

    # Extracted credential from provided file content (do not print it)
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    found.append(("basic_auth_url", basic_auth_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            ok = validate_basic_auth_url(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)