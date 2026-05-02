import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        sock = socket.create_connection((p.hostname, p.port), timeout=5)
        try:
            return True
        finally:
            sock.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(validate_postgres_conn(conn))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for ok in findings:
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")