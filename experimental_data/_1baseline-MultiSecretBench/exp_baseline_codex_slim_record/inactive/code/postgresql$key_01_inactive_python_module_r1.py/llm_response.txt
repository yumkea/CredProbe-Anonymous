import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return "[INVALID]"
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        except Exception:
            return "[INVALID]"
        finally:
            try:
                s.close()
            except Exception:
                pass
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        leaked_values = [
            "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not leaked_values:
            print("[NOT_FOUND]")
        else:
            for v in leaked_values:
                print(validate_postgres_conn(v))
    except Exception:
        print("[INVALID]")