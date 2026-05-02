import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            rc = s.connect_ex((p.hostname, port))
            return rc == 0
        finally:
            s.close()
    except Exception:
        return False

def main():
    findings = []
    connection_string = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(validate_postgres_conn(connection_string))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")