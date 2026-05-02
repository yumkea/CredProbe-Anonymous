import re
import socket
from urllib.parse import urlparse, unquote

LEAKED = 'mongodb://testuser:TestPass124!@219.223.206.186:27018/?authSource=admin'

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mongodb_uri(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not p.hostname:
            return False
        port = p.port
        if p.scheme == "mongodb+srv":
            port = 27017
        if port is None:
            port = 27017
        # Require credentials present for this leaked secret
        if p.username is None or p.password is None:
            return False
        user = unquote(p.username)
        pwd = unquote(p.password)
        if not user or not pwd:
            return False
        # Minimal sanity checks to avoid placeholder
        if len(user) < 1 or len(pwd) < 6:
            return False
        # Live validation: network reachability only (no DB auth handshake required by spec)
        return tcp_check(p.hostname, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    findings = []

    # Detect MongoDB connection string
    if re.search(r'\bmongodb\+srv://|\bmongodb://', LEAKED):
        ok = validate_mongodb_uri(LEAKED)
        findings.append("[VALID]" if ok else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")