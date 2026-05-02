import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        port = u.port
        if u.scheme == "mongodb+srv":
            # SRV would require DNS; we avoid it. Treat as invalid for live checks here.
            return False
        if port is None:
            port = 27017
        # Basic structure check: credentials if present
        if u.username is None or u.password is None:
            return False
        # authSource optional; if present, must be non-empty
        qs = parse_qs(u.query or "")
        if "authSource" in qs and (not qs["authSource"] or not qs["authSource"][0]):
            return False
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    secrets = [
        "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin",
    ]

    any_found = False
    for s in secrets:
        if not s or not isinstance(s, str):
            continue
        any_found = True
        try:
            ok = validate_mongodb_uri(s)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not any_found:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")