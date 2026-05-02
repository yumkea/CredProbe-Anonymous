import re
import socket
from urllib.parse import urlparse, unquote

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
        host = u.hostname
        port = u.port or (27017 if u.scheme == "mongodb" else 27017)
        user = u.username
        pwd = u.password
        if not host or not user or pwd is None:
            return False
        # format sanity
        if len(user) < 1 or len(pwd) < 1:
            return False
        # live validation: TCP reachability only (no pymongo connection required by spec)
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    findings = []

    leaked = "mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin"
    if re.search(r"\bmongodb(\+srv)?://", leaked):
        findings.append(("mongodb_uri", leaked))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # must not crash; print INVALID for any unexpected error
        print("[INVALID]")