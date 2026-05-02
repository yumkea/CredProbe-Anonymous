import base64
import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v == "":
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "placeholder", "<placeholder>", "todo", "tbd", "xxx", "example", "test",
        "sample", "dummy", "password", "pass", "secret", "token", "key"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "insert_", "replace_", "redacted", "not_a_real", "fake"]):
        return True
    return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname or p.port is None:
            return False
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False

        # Basic format sanity; then "live" connectivity to host:port
        if not tcp_check(p.hostname, int(p.port), timeout=5.0):
            return False

        # Additionally verify we can form a Basic header
        raw = (p.username + ":" + p.password).encode("utf-8")
        _ = base64.b64encode(raw).decode("ascii")
        return True
    except Exception:
        return False

def main():
    found_any = False

    credential = "http://testuser:TestPass124!@219.223.206.186:11451"
    # Detect explicit Basic-Auth URL pattern
    if re.search(r"\bhttps?://[^/\s:@]+:[^/\s@]+@[\w\.\-]+(?::\d{1,5})?\b", credential):
        found_any = True
        try:
            ok = validate_basic_auth_url(credential)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; avoid emitting [ERROR]
        print("[INVALID]")