import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = p.hostname
        port = p.port or 5432
        user = p.username
        password = p.password
        dbname = (p.path or "").lstrip("/")
        if not (host and user and password and dbname):
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            rc = s.connect_ex((host, port))
            if rc == 0:
                return "[VALID]"
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        credential = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(validate_postgres_conn(credential))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(r)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")