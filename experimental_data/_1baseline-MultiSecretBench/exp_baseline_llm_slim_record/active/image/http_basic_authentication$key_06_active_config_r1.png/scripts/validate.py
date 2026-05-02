import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key", "your-token",
        "your_token", "todo", "tbd", "placeholder", "<placeholder>", "example", "test",
        "xxx", "xxxx", "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        with socket.create_connection((host, port), timeout=timeout):
            pass
        return True
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    leaked_secret = "http://testuser:TestPass123!@219.223.206.186:11451"

    if leaked_secret and "://" in leaked_secret:
        found_any = True
        try:
            ok = validate_basic_auth_url(leaked_secret, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.stdout.write("[INVALID]\n")
        sys.exit(0)