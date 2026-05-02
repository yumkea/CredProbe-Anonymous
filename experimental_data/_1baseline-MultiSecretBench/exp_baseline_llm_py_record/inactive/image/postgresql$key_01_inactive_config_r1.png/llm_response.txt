import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host or not (1 <= int(port) <= 65535):
            return False
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    results = []

    leaked = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Detect PostgreSQL connection string
    if re.search(r"\bpostgres(?:ql)?://", leaked):
        ok = validate_postgres_tcp(leaked, timeout=5.0)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")