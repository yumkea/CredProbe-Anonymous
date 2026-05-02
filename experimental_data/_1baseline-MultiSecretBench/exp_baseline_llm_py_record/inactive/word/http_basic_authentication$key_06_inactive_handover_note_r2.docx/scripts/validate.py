import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourapikeyhere",
        "yourpassword", "your_password", "password", "pass", "secret", "token", "apikey",
        "example", "test", "todo", "<placeholder>", "placeholder", "xxx", "xxxx"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "example" in v or "placeholder" in v:
        return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"
        if len(p.password) < 4:
            return "[INVALID]"
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        # Live validation: TCP connectivity to host:port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((p.hostname, int(port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    # Embedded from provided file content (no file I/O)
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect: URL-embedded Basic Auth user:pass@host
    if re.search(r'^[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@[^/\s]+', basic_auth_url.strip()):
        findings.append(("basic_auth_url", basic_auth_url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        print(validate_basic_auth_url(val))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID on unexpected error
        print("[INVALID]")