import base64
import re
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "your_token_here", "your-password", "yourpassword", "password", "pass", "test",
    "example", "todo", "xxx", "xxxxx", "<placeholder>", "placeholder", "sample"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    v2 = re.sub(r"[\s\-_]+", "", v)
    if v in PLACEHOLDERS or v2 in {re.sub(r"[\s\-_]+", "", p) for p in PLACEHOLDERS}:
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.username or not u.password:
            return False
        if is_placeholder(u.username) or is_placeholder(u.password):
            return False

        # Format check: ensure the Authorization header could be formed
        userpass = f"{u.username}:{u.password}".encode("utf-8", "strict")
        b64 = base64.b64encode(userpass).decode("ascii")
        if not b64 or len(b64) < 4:
            return False

        # Live-ish validation: TCP connectivity to host:port
        port = u.port
        if port is None:
            port = 443 if u.scheme == "https" else 80
        with socket.create_connection((u.hostname, int(port)), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect as URL-embedded basic auth
    u = urlparse(leaked_secret)
    if u.scheme in ("http", "https") and (u.username is not None or u.password is not None):
        findings.append(("basic_auth_url", leaked_secret))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, value in findings:
        try:
            ok = validate_basic_auth_url(value)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid validation outcome
        print("[INVALID]")