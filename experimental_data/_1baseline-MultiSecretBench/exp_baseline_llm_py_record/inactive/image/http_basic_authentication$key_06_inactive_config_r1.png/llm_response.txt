import re
import sys
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "<placeholder>",
        "placeholder", "dummy", "test_key", "testtoken", "sample"
    ]
    if low in placeholders:
        return True
    for p in placeholders:
        if low.startswith(p):
            return True
    return False

def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    if not url or is_placeholder(url):
        return False
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        host = p.hostname
        if not host:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if not (1 <= int(port) <= 65535):
            return False
        if len(p.password) < 6:
            return False

        # Live validation: TCP reachability to host:port
        try:
            with socket.create_connection((host, int(port)), timeout=timeout):
                return True
        except Exception:
            return False
    except Exception:
        return False

def validate_http_basic_auth_header_value(b64: str) -> bool:
    if not b64 or is_placeholder(b64):
        return False
    try:
        raw = base64.b64decode(b64.strip(), validate=True)
        s = raw.decode("utf-8", errors="strict")
        if ":" not in s:
            return False
        u, pw = s.split(":", 1)
        if not u or not pw:
            return False
        if is_placeholder(u) or is_placeholder(pw):
            return False
        return True
    except Exception:
        return False

def main():
    candidates = []

    # Extracted from file content:
    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Treat as Basic Auth URL (embedded user:pass@host)
    candidates.append(("basic_auth_url", leaked_secret))

    any_found = False
    outputs = []

    for kind, value in candidates:
        if value and value.strip():
            any_found = True
            try:
                if kind == "basic_auth_url":
                    outputs.append("[VALID]" if validate_basic_auth_url(value) else "[INVALID]")
                elif kind == "basic_auth_header":
                    outputs.append("[VALID]" if validate_http_basic_auth_header_value(value) else "[INVALID]")
                else:
                    outputs.append("[INVALID]")
            except Exception:
                outputs.append("[INVALID]")

    if not any_found:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding set (fallback to single INVALID)
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)