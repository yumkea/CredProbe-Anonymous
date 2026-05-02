import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port if u.port else 5432
        if port <= 0 or port > 65535:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return tcp_check(u.hostname, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        findings = []

        leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

        if isinstance(leaked_secret, str) and leaked_secret.strip().startswith(("postgresql://", "postgres://")):
            findings.append(("postgres_uri", leaked_secret.strip()))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "postgres_uri":
                    ok = validate_postgres_uri(value)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()