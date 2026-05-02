import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "xxxx", "todo", "<placeholder>", "example", "test_key",
        "dummy", "sample", "replace_me", "password", "pass", "apikey", "api_key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key_here", "your_api_key", "your token", "your-token", "yourpassword", "your_password"]):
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
        user = p.username
        pwd = p.password
        if not user or not pwd:
            return False
        if is_placeholder(user) or is_placeholder(pwd):
            return False
        # Ensure host resolves syntactically; prefer not to claim validity without auth
        # Do a TCP connectivity check to the specified endpoint as "live" validation signal.
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if port < 1 or port > 65535:
            return False

        # Basic sanity checks for credential strength/format (not decisive)
        if len(pwd) < 8:
            return False

        # TCP connect with timeout
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5.0)
        try:
            s.connect((p.hostname, port))
        finally:
            try:
                s.close()
            except Exception:
                pass

        # Validate that "Authorization: Basic ..." would be well-formed
        token = base64.b64encode((f"{user}:{pwd}").encode("utf-8")).decode("ascii")
        if not re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", token or ""):
            return False
        return True
    except Exception:
        return False

def main():
    found_any = False

    leakedSecret = "http://testuser:TestPass123!@219.223.206.186:11451"
    found_any = True
    try:
        ok = validate_basic_auth_url(leakedSecret)
        print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding (but if none found, still NOT_FOUND)
        # Since in this file we always have one candidate, print INVALID.
        print("[INVALID]")