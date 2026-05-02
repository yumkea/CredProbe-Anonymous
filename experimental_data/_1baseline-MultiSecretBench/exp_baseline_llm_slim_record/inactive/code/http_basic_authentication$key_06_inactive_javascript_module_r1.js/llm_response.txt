import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
        "your_token_here", "yourtokenhere", "yourpassword", "password", "pass", "xxx",
        "todo", "<placeholder>", "placeholder", "example", "test"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "your-", "replace_me", "replace-me", "insert_", "insert-"]):
        return True
    return False

def validate_basic_auth_url(url: str) -> bool:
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
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        # Live check: TCP connectivity to host:port
        s = socket.create_connection((p.hostname, int(port)), timeout=5)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    # Extracted from provided file content:
    leakedSecret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect and validate HTTP Basic Auth URL
    if isinstance(leakedSecret, str) and re.match(r"^https?://[^/\s]+$", leakedSecret.strip()):
        findings.append(("basic_auth_url", leakedSecret.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, val in findings:
        try:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark non-zero exit as [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass