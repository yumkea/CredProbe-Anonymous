import socket
import sys
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username:
            return False
        if u.password is None or u.password == "":
            return False
        if not u.path or u.path == "/":
            return False
        return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []

        # Detected in file:
        # postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
        conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        found.append(("postgres_conn_string", conn))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, v in found:
            ok = validate_postgres_url(v)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not raise; mark as invalid for this item-less scenario.
        print("[INVALID]")

if __name__ == "__main__":
    main()