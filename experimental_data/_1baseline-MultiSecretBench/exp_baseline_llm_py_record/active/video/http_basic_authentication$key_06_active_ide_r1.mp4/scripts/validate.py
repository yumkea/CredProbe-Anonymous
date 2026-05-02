import socket
from urllib.parse import urlparse, unquote

LEAKED_SECRET_URL = "http://testuser:TestPass123!@219.223.206.186:11451"


def validate_basic_auth_url(url: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if not user or not pwd:
            return False
        # Live validation: TCP connectivity to host:port
        with socket.create_connection((u.hostname, int(u.port)), timeout=timeout):
            return True
    except Exception:
        return False


def main() -> None:
    try:
        found = [LEAKED_SECRET_URL] if LEAKED_SECRET_URL else []
        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            ok = validate_basic_auth_url(item, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; on unexpected error, mark the detected item invalid
        print("[INVALID]")


if __name__ == "__main__":
    main()