import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.port or not p.username or p.password is None:
        return False
    try:
        sock = socket.create_connection((p.hostname, p.port), timeout=5)
        sock.close()
        return True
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
            for f in findings:
                print("[VALID]" if validate_postgres_conn(f) else "[INVALID]")
    except Exception:
        print("[INVALID]")