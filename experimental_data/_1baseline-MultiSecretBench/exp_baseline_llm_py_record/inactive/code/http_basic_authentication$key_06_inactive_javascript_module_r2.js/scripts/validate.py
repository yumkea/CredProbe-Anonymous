import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
    "yourpassword", "your_password", "password", "pass", "passwd", "pwd",
    "todo", "tbd", "xxx", "xxxxx", "example", "test", "<placeholder>", "placeholder",
    "sample", "dummy", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]+", v):
        return True
    if "your_" in v or "your-" in v:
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        if p.port is None:
            return False
        return True
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

        # Detect HTTP Basic Auth in URL (user:pass@host)
        if re.search(r"^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@[^/\s:@]+(?::\d+)?", leaked_secret.strip()):
            if validate_basic_auth_url(leaked_secret):
                p = urlparse(leaked_secret)
                host = p.hostname
                port = int(p.port) if p.port is not None else (443 if p.scheme == "https" else 80)
                # Live validation per guidance: for Basic Auth where service unknown -> format check only;
                # additionally, do a TCP reachability check to validate endpoint is reachable.
                if tcp_reachable(host, port, timeout=5.0):
                    findings.append(True)
                else:
                    findings.append(False)
            else:
                findings.append(False)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()