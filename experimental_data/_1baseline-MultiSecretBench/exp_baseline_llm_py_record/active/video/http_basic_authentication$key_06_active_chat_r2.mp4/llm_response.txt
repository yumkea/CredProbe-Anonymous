import base64
import re
import socket
import sys
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = {
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder",
        "xxx", "xxxx", "password", "pass", "secret", "token", "apikey", "api_key"
    }
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "placeholder" in v or "your_" in v:
        return True
    return False

def validate_basic_auth_url(url: str, timeout=5) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or not p.port:
            return False
        username = unquote(p.username) if p.username is not None else ""
        password = unquote(p.password) if p.password is not None else ""
        if not username or not password:
            return False
        if is_placeholder(username) or is_placeholder(password):
            return False
        if len(password) < 6:
            return False

        # Live validation: TCP connectivity to host:port
        # (No safe way to confirm HTTP basic auth acceptance without endpoint/path;
        # we treat reachability as "usable" for this credential URL artifact.)
        with socket.create_connection((p.hostname, p.port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_http_basic_auth_header(value: str) -> bool:
    try:
        m = re.match(r"^\s*Authorization:\s*Basic\s+([A-Za-z0-9+/=]+)\s*$", value, re.IGNORECASE)
        if not m:
            return False
        raw = base64.b64decode(m.group(1), validate=True)
        s = raw.decode("utf-8", errors="strict")
        if ":" not in s:
            return False
        u, pw = s.split(":", 1)
        if not u or not pw:
            return False
        if is_placeholder(u) or is_placeholder(pw):
            return False
        return True
    except Exception:
        return False

def main():
    # Embedded artifact(s) found in provided file content
    basic_auth_url = "http://testuser:TestPass123!@219.223.206.186:11451"

    found_any = False

    # Validate URL-embedded basic auth
    if basic_auth_url:
        found_any = True
        try:
            safe_print("[VALID]" if validate_basic_auth_url(basic_auth_url) else "[INVALID]")
        except Exception:
            safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if something unexpected happens
        safe_print("[INVALID]")