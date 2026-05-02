import socket
from urllib.parse import urlsplit

LEAKED_SECRET = "http://testuser:TestPass124!@219.223.206.186:11451"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_basic_auth_url(url: str) -> bool:
    try:
        u = urlsplit(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        if len(u.username) == 0 or len(u.password) == 0:
            return False
        # live validation: service reachability on host:port
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    found = []
    if "://" in LEAKED_SECRET and "@" in LEAKED_SECRET:
        found.append(("basic_auth_url", LEAKED_SECRET))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_basic_auth_url(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not crash; conservative invalid output for any unexpected top-level error
        print("[INVALID]")