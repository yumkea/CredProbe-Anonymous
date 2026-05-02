import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "placeholder", "<placeholder>", "example", "sample", "test", "xxx", "xxxxx",
        "password", "pass", "user", "username", "apikey", "api_key", "token", "secret"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v:
        return True
    if v.startswith("example") or v.startswith("sample"):
        return True
    return False

def tcp_connect(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return False
    if not p.hostname or p.port is None:
        return False
    if p.username is None or p.password is None:
        return False
    if len(p.username) < 1 or len(p.password) < 1:
        return False
    if is_placeholder(p.username) or is_placeholder(p.password):
        return False
    # Live validation proxy: host:port reachability with timeout
    return tcp_connect(p.hostname, int(p.port), timeout=5.0)

def main():
    # Embedded from file content (do not print these values)
    basic_auth_url = "http://testuser:TestPass124!@219.223.206.186:11451"

    found_any = False
    results = []

    # Detect and validate HTTP Basic Auth URL-embedded credentials
    if re.search(r'^(https?)://[^/\s:@]+:[^/\s@]+@[^/\s:]+:\d+', basic_auth_url.strip()):
        found_any = True
        try:
            results.append("[VALID]" if validate_basic_auth_url(basic_auth_url) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")