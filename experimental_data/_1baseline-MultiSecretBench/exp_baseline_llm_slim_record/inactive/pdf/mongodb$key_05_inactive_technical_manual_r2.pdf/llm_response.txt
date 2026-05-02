import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_conn_str(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port or (27017 if p.scheme == "mongodb" else 27017)
        if port <= 0 or port > 65535:
            return False
        # Live validation per constraints: only connectivity check (no DB auth/write)
        return tcp_check(p.hostname, port, timeout=5)
    except Exception:
        return False

def main():
    found = []
    mongodb_uri = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    found.append(("mongodb_conn", mongodb_uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "mongodb_conn":
                ok = validate_mongodb_conn_str(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")