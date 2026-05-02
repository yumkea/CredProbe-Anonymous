import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None:
            return False
        port = u.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((u.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = [
            "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_postgres_conn(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")