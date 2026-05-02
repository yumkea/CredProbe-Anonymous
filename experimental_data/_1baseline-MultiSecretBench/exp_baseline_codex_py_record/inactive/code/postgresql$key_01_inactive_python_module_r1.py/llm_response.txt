import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname:
            return "[INVALID]"
        port = p.port or 5432
        if not p.username or p.password is None:
            return "[INVALID]"
        if not p.path or p.path == "/":
            return "[INVALID]"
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
        findings = [
            ("postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb", "postgres")
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for value, kind in findings:
                if kind == "postgres":
                    print(validate_postgres_conn(value))
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")