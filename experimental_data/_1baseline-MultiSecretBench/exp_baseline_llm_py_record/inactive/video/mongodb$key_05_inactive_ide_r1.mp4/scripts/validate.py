import socket
from urllib.parse import urlparse, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_conn_str(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb":
            if port is None:
                port = 27017
            if not (1 <= int(port) <= 65535):
                return False
        if p.username is not None and len(p.username) == 0:
            return False
        if p.password is not None and len(p.password) == 0:
            return False
        if p.username is not None:
            _ = unquote(p.username)
        if p.password is not None:
            _ = unquote(p.password)
        # "Live" check per requirements: TCP reachability for host:port
        if p.scheme == "mongodb+srv":
            # Can't reliably infer SRV target/port without DNS; treat as format-only valid
            return True
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []
        # Extracted from provided file content
        leaked_secret = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
        findings.append(("mongodb_conn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            ok = validate_mongodb_conn_str(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID on any error.
        print("[INVALID]")

if __name__ == "__main__":
    main()