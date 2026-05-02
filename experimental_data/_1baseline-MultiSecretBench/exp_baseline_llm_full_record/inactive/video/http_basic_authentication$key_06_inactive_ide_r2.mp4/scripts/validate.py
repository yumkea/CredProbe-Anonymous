import base64
import re
import socket
import sys
from urllib.parse import urlparse

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

def safe_print(label: str) -> None:
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "yourkey", "your-key", "your key",
        "todo", "tbd", "fixme", "example", "test", "xxx", "<placeholder>", "placeholder",
        "sample", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> str:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return "[INVALID]"
        if not p.hostname or p.username is None or p.password is None:
            return "[INVALID]"
        if is_placeholder(p.username) or is_placeholder(p.password):
            return "[INVALID]"

        # Basic Auth validation preference: try connecting to host:port (reachability).
        host = p.hostname
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80

        # Optional: sanity checks
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"

        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                return "[VALID]"
        except OSError:
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def detect_secrets(text: str):
    findings = []

    # URL-embedded basic auth
    for m in re.finditer(r'\bhttps?://[^\s\'"]+\b', text):
        u = m.group(0)
        # only keep if it has user:pass@
        if re.search(r'://[^/\s\'"]+?:[^@\s\'"]+?@', u):
            findings.append(("basic_auth_url", u))

    return findings

def main():
    try:
        file_text = LEAKED_SECRET  # content includes the leaked secret; embed directly
        secrets = detect_secrets(file_text)

        if not secrets:
            safe_print("[NOT_FOUND]")
            return

        for typ, val in secrets:
            if typ == "basic_auth_url":
                safe_print(validate_basic_auth_url(val))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for the single attempted validation
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()