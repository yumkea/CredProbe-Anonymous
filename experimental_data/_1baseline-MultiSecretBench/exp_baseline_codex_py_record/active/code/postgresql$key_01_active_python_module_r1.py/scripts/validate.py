import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.port or not p.path or len(p.path) <= 1:
            return "[INVALID]"
        if p.username is None or p.password is None:
            return "[INVALID]"
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, p.port))
        finally:
            s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            ("postgres_conn", "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"),
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "postgres_conn":
                    print(validate_postgres_conn(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")