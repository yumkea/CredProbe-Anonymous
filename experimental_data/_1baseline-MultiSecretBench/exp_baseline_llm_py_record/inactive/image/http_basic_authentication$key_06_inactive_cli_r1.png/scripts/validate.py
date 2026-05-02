import re
import sys
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "password",
        "pass", "secret", "token", "apikey", "api_key", "key"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not isinstance(port, int):
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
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
        if len(p.username) < 1 or len(p.password) < 1:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        # live validation: TCP reachability to host:port
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []

    leaked_secret_value = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect HTTP Basic Auth URL with embedded credentials
    if re.search(r"^https?://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+", leaked_secret_value.strip()):
        found.append(("basic_auth_url", leaked_secret_value))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")