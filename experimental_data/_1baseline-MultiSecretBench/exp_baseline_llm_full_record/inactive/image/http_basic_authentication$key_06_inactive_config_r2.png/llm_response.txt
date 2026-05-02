import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
    "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "password",
    "pass", "secret", "token", "key"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    # Validate URL-embedded user:pass@host:port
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
        if not p.username or not p.password:
            return False
        # Ensure username/password are not placeholders
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False

        # Basic format: ensure we can build an Authorization header
        try:
            token = base64.b64encode((p.username + ":" + p.password).encode("utf-8")).decode("ascii")
            if not token or not re.fullmatch(r"[A-Za-z0-9+/=]+", token):
                return False
        except Exception:
            return False

        # "Live" validation: TCP connectivity to host:port (as per DB rules; for HTTP Basic we avoid sending creds)
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        return tcp_reachable(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect URL-embedded basic auth
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s]+:[^@\s]+@[^/\s]+', leaked_secret.strip()):
        try:
            ok = validate_basic_auth_url(leaked_secret)
            findings.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(findings) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid if unexpected error
        sys.stdout.write("[INVALID]\n")