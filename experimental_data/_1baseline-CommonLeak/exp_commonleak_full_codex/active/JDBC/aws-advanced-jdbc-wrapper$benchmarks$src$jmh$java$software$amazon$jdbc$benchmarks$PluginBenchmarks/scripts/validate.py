import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname:
            return False
        port = p.port or 5432
        if not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        connection_string = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        results.append("[VALID]" if validate_postgres_conn(connection_string) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)