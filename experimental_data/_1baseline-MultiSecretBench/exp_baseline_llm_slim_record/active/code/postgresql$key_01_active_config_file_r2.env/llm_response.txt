import re
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not (host and dbname and user and password):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            cur.close()
            return row == (1,)
        finally:
            conn.close()
    except Exception:
        return False

def main():
    found_any = False
    labels = []

    leaked = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    if isinstance(leaked, str) and re.search(r"^(postgresql|postgres)://", leaked.strip(), re.IGNORECASE):
        found_any = True
        ok = validate_postgres_conn_str(leaked.strip(), timeout=5)
        labels.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)