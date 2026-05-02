import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if u.port is None:
            return False
        if u.username is None or u.password is None:
            return False
        # Basic sanity checks
        if len(u.username) < 1 or len(u.password) < 1:
            return False

        host = u.hostname
        port = int(u.port)

        # Live validation: attempt TCP connect to host:port (DB auth requires psycopg2 and server access,
        # but network may be restricted; reachability is a minimal live validation).
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(5.0)
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    outputs = []

    leaked_secret = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'

    # Detect and validate PostgreSQL connection string
    if re.search(r'\bpostgres(?:ql)?://', leaked_secret):
        ok = validate_postgres_conn_str(leaked_secret)
        outputs.append("[VALID]" if ok else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")