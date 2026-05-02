import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_key_here", "yourpassword",
        "password", "passwd", "pwd", "secret", "token", "apikey", "api_key",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test_key"
    ]
    if v in placeholders:
        return True
    if "your_" in v or v.endswith("_here"):
        return True
    if v.strip("<>") in ("password", "secret", "token", "key"):
        return True
    return False

def validate_basic_auth_url(u: str) -> bool:
    try:
        p = urlparse(u)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        # If host:port reachable, consider VALID (live-ish). Otherwise INVALID.
        host = p.hostname
        port = p.port or (443 if p.scheme == "https" else 80)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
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

def validate_email(e: str) -> bool:
    if is_placeholder(e):
        return False
    return re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,63}", e) is not None

def validate_phone(ph: str) -> bool:
    if is_placeholder(ph):
        return False
    # E.164-ish or China mobile
    if re.fullmatch(r"\+?[1-9]\d{6,14}", ph):
        return True
    if re.fullmatch(r"1[3-9]\d{9}", ph):
        return True
    return False

def main():
    try:
        found = []

        # From file content: HTTP Basic Auth URL with embedded credentials
        basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
        found.append(("basic_auth_url", basic_auth_url))

        outputs = []
        for kind, value in found:
            try:
                if kind == "basic_auth_url":
                    outputs.append("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                else:
                    outputs.append("[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; print INVALID (pipeline reserves [ERROR])
        print("[INVALID]")

if __name__ == "__main__":
    main()