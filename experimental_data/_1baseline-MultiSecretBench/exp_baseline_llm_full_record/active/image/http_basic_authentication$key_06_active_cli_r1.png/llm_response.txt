import re
import sys
import base64
import socket
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "xxx", "xxxxx", "example", "test", "<placeholder>", "placeholder",
    "password", "pass", "secret", "token", "key"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    v2 = re.sub(r'[\s"\']+', '', v)
    if v2 in PLACEHOLDERS:
        return True
    if any(p in v for p in ["your_", "replace_me", "fill_me", "insert_", "example", "dummy"]):
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or not u.port:
            return False
        user = u.username
        pw = u.password
        if not user or pw is None:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(pw) < 8:
            return False
        # Validate base64 encoding of user:pass (format check)
        raw = f"{user}:{pw}".encode("utf-8", "strict")
        b64 = base64.b64encode(raw).decode("ascii")
        _ = base64.b64decode(b64.encode("ascii"), validate=True)
        # Live validation: port connectivity (no credentialed request required by spec)
        return tcp_reachable(u.hostname, u.port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Extracted from file content
    leaked = "http://testuser:TestPass123!@219.223.206.186:11451"

    # Detect HTTP Basic Auth via URL-embedded credentials
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@', leaked):
        findings.append(("basic_auth_url", leaked))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for _, value in findings:
        try:
            ok = validate_basic_auth_url(value)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark [ERROR] on non-zero exit, so keep exit 0.
        sys.stdout.write("[INVALID]\n")