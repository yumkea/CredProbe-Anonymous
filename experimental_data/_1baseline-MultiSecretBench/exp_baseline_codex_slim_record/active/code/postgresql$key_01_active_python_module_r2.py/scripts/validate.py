import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port:
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []
        leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(("postgresql_conn", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "postgresql_conn":
                print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()