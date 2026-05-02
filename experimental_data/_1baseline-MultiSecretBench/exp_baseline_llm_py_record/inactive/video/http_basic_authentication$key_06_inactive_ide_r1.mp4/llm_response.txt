import socket
from urllib.parse import urlparse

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
        if not p.hostname or not p.port:
            return False
        if p.username is None or p.password is None:
            return False
        if len(p.username) == 0 or len(p.password) == 0:
            return False
        # Avoid placeholder-ish credentials
        low_u = p.username.strip().lower()
        low_pw = p.password.strip().lower()
        placeholders = {"changeme", "change_me", "your_username", "your_password", "password", "passwd", "test", "example", "todo", "xxx", "replace_me"}
        if low_u in placeholders or low_pw in placeholders:
            return False
        # Live validation (reachability). No HTTP request per requirements; just TCP connect.
        return tcp_check(p.hostname, int(p.port), timeout=5.0)
    except Exception:
        return False

def main() -> None:
    found = []

    leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
    found.append(("basic_auth_url", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, value in found:
        try:
            if validate_basic_auth_url(value):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0, and must not print [ERROR]
        print("[INVALID]")