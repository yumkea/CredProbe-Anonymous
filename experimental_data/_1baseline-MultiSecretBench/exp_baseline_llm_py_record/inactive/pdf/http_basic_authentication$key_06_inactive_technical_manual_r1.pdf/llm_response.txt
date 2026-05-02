import base64
import re
import socket
from urllib.parse import urlparse

TIMEOUT = 5.0

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_passwd", "your_pwd",
    "your_token", "your_secret", "your_key", "your_api_key", "yourapikey",
    "your_key_here", "your_api_key_here", "todo", "tbd", "example", "test", "xxx",
    "<placeholder>", "placeholder", "sample"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    v2 = re.sub(r"[\s_\-\.]+", "", v)
    if v2 in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x+", v2):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "pass" in v):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        try:
            auth = f"{p.username}:{p.password}".encode("utf-8")
            base64.b64encode(auth)
        except Exception:
            return False
        return tcp_connect(p.hostname, p.port, TIMEOUT)
    except Exception:
        return False

def main():
    found = []

    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"
    found.append(("basic_auth_url", basic_auth_url))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "basic_auth_url":
                ok = validate_basic_auth_url(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")