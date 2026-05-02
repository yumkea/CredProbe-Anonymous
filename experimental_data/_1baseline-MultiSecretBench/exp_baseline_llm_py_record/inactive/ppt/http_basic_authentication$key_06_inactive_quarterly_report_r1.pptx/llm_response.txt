import re
import sys
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "example", "sample", "dummy",
        "placeholder", "<placeholder>", "xxx", "xxxx", "testkey", "test_key"
    ]
    return any(p in v for p in placeholders)

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    if not url or is_placeholder(url):
        return False
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.username or not p.password:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    if not p.hostname:
        return False
    port = p.port
    if port is None:
        port = 443 if p.scheme == "https" else 80
    if not (1 <= int(port) <= 65535):
        return False
    # Live validation: connectivity to host:port (no credential echo, no auth attempt)
    return tcp_reachable(p.hostname, int(port), timeout=5.0)

def main():
    findings = []

    # Extracted from provided file content (hardcoded, no file I/O)
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"

    # Detect URL-embedded Basic Auth
    if re.search(r'^(https?)://[^/\s]+:[^@\s]+@[^/\s]+(:\d+)?', basic_auth_url.strip()):
        findings.append(("basic_auth_url", basic_auth_url))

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
        # Must not raise; output INVALID as safe fallback
        print("[INVALID]")
        sys.exit(0)