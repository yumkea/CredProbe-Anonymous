import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port if p.port is not None else (27017 if p.scheme == "mongodb" else 27017)
        if p.scheme == "mongodb+srv":
            return True
        if p.username is None or p.password is None:
            return False
        qs = parse_qs(p.query or "")
        auth_sources = qs.get("authSource", [])
        if not auth_sources:
            return False
        if port < 1 or port > 65535:
            return False
        return tcp_check(p.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    mongodb_conn = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    findings.append(("mongodb_uri", mongodb_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")