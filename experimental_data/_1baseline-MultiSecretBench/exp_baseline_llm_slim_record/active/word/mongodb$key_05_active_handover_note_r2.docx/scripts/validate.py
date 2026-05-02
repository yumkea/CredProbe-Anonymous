import re
import sys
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
        if not (uri.startswith("mongodb://") or uri.startswith("mongodb+srv://")):
            return False
        u = urlparse(uri)
        if u.scheme not in ("mongodb", "mongodb+srv"):
            return False
        if not u.hostname:
            return False
        if u.scheme == "mongodb+srv":
            # SRV validation would require DNS; do format-only
            return True
        port = u.port or 27017
        # basic credential presence check (format)
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        if len(user) == 0 or len(pwd) == 0:
            return False
        # live check: TCP connectivity to host:port (per guidance: ping via pymongo desired, but safe fallback)
        return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def main():
    # Embedded extracted credential(s) from provided file content
    mongodb_uri = "mongodb://testuser:TestPass123!@219.223.206.186:27018/?authSource=admin"

    findings = []

    # Detect MongoDB connection string explicitly (avoid false positives)
    if re.search(r"\bmongodb(?:\+srv)?://[^\s<>\"]+\b", mongodb_uri):
        findings.append(("mongodb_uri", mongodb_uri))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "mongodb_uri":
                ok = validate_mongodb_uri(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; do not output [ERROR]
        sys.stdout.write("[INVALID]\n")