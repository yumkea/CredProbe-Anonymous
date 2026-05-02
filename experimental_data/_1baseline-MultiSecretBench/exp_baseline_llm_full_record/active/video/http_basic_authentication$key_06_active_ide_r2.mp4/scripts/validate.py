import base64
import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "http://testuser:TestPass123!@219.223.206.186:11451"

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        if not host or not port:
            return False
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
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # Basic sanity: ensure credentials don't look like placeholders
        placeholder_re = re.compile(r"^(x+|test|example|changeme|your[_-]?(user|pass|password|key|token)|todo|null|none)$", re.I)
        if placeholder_re.match(p.username.strip()) or placeholder_re.match(p.password.strip()):
            return False

        # Validate that username:password could be encoded for Basic auth
        cred = f"{p.username}:{p.password}".encode("utf-8", "strict")
        base64.b64encode(cred)

        # Live-ish check allowed by spec: ensure service is reachable (TCP connect)
        return tcp_connect(p.hostname, p.port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = [("basic_auth_url", LEAKED_SECRET)]
        if not findings:
            print("[NOT_FOUND]")
            return

        for _, value in findings:
            ok = validate_basic_auth_url(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on unexpected error print INVALID
        print("[INVALID]")

if __name__ == "__main__":
    main()