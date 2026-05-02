import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        leaked = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        found = [leaked]
        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                if validate_postgres_conn(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")