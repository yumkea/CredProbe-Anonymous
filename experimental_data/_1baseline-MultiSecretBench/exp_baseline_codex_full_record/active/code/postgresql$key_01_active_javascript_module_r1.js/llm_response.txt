import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or 5432
        if not host:
            return "[INVALID]"
        s = socket.create_connection((host, port), timeout=5)
        s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(validate_postgres_conn(leaked_secret))
        if findings:
            for r in findings:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")