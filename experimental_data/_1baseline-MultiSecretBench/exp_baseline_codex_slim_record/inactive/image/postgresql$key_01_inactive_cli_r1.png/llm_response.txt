import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        port = parsed.port if parsed.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((parsed.hostname, port))
            return True
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    results = []
    try:
        leaked_value = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        is_valid = validate_postgres_conn_str(leaked_value)
        results.append("[VALID]" if is_valid else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")