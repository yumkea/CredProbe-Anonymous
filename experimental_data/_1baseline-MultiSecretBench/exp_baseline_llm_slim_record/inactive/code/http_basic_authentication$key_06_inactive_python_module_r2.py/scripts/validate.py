import re
import socket
from urllib.parse import urlparse

TIMEOUT = 5.0

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
    "password", "pass", "secret", "token", "apikey", "api_key"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    if lv.startswith("example") or lv.endswith("example"):
        return True
    return False

def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if port is None:
            port = 443 if p.scheme == "https" else 80
        if p.username is None or p.password is None:
            return False
        if is_placeholder(p.username) or is_placeholder(p.password):
            return False
        if len(p.password) < 6:
            return False
        # Live-ish validation: verify service reachability on host:port
        return tcp_reachable(p.hostname, int(port))
    except Exception:
        return False

def main():
    found_any = False
    try:
        # Detect HTTP Basic Auth URL form: scheme://user:pass@host[:port][/...]
        val = LEAKED_SECRET
        if isinstance(val, str) and re.search(r'^(https?)://[^/\s:@]+:[^/\s@]+@[^/\s]+', val.strip()):
            found_any = True
            ok = validate_basic_auth_url(val.strip())
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for this detected item
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()