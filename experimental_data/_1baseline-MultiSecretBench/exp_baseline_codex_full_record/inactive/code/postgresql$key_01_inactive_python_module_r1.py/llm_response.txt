import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str) -> str:
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            s.close()
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(validate_postgres_conn(leaked_secret))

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