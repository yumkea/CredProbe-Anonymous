import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "password", "admin", "root"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    if v.strip("*") in ("x",):
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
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
        if len(p.password) < 8:
            return False

        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        # Live validation: TCP connectivity to host:port (no HTTP request required by spec for Basic Auth)
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_header(candidate: str) -> bool:
    try:
        m = re.search(r'Authorization\s*:\s*Basic\s+([A-Za-z0-9+/=]+)', candidate, re.IGNORECASE)
        if not m:
            return False
        b64 = m.group(1)
        raw = base64.b64decode(b64, validate=True)
        if b":" not in raw:
            return False
        user, pwd = raw.split(b":", 1)
        user_s = user.decode("utf-8", "ignore").strip()
        pwd_s = pwd.decode("utf-8", "ignore").strip()
        if not user_s or not pwd_s:
            return False
        if is_placeholder(user_s) or is_placeholder(pwd_s):
            return False
        if len(pwd_s) < 8:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    # Embedded value extracted from file content
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"
    findings.append(("basic_auth_url", basic_auth_url))

    outputs = []
    any_found = False

    for kind, val in findings:
        if not val or not isinstance(val, str):
            continue
        any_found = True
        try:
            if kind == "basic_auth_url":
                outputs.append("[VALID]" if validate_basic_auth_url(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not any_found:
        print("[NOT_FOUND]")
        return

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        if line not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            line = "[INVALID]"
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")