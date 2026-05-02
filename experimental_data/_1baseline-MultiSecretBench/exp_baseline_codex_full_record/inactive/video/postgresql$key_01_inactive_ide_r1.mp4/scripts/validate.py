import socket
from urllib.parse import urlparse

def validate_postgres(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        s = socket.create_connection((p.hostname, p.port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        secrets = [
            "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not secrets:
            print("[NOT_FOUND]")
            return
        for sec in secrets:
            if validate_postgres(sec):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()