import re
import sys
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "yourtoken", "your_token", "todo", "tbd", "xxx", "<placeholder>", "placeholder",
        "example", "sample", "test_key", "testtoken"
    ]
    if low in placeholders:
        return True
    if "your_" in low or "replace" in low:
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
        if len(p.username) < 1 or len(p.password) < 6:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        # Connectivity check (TCP)
        try:
            with socket.create_connection((p.hostname, int(port)), timeout=5):
                pass
            return True
        except Exception:
            # If unreachable, treat as INVALID (can't be verified usable)
            return False
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content
    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect URL-embedded basic auth: scheme://user:pass@host[:port]
    try:
        if re.search(r'^\s*https?://[^/\s:@]+:[^@\s/]+@[^/\s]+', leaked_secret.strip()):
            ok = validate_basic_auth_url(leaked_secret.strip())
            findings.append(ok)
    except Exception:
        findings.append(False)

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    out_lines = []
    for ok in findings:
        out_lines.append("[VALID]" if ok else "[INVALID]")
    sys.stdout.write("\n".join(out_lines) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for safety and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass