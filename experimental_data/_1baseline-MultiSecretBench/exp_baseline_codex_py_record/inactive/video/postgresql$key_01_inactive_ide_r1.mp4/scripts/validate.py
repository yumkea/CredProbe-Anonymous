import socket
from urllib.parse import urlparse

def validate_postgres(conn_str: str) -> bool:
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.port or not parsed.username or parsed.password is None or not parsed.path or parsed.path == "/":
            return False
        s = socket.create_connection((parsed.hostname, parsed.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(("postgresql", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "postgresql":
                    print("[VALID]" if validate_postgres(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")