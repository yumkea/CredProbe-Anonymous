import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not host or not user or not pwd or not dbname:
            return False

        try:
            import psycopg2
        except Exception:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            row = cur.fetchone()
            cur.close()
            return row is not None and row[0] == 1
        finally:
            conn.close()
    except Exception:
        return False

def find_secrets(text: str):
    found = []
    m = re.search(r'LEAKED_SECRET\s*=\s*"(postgres(?:ql)?://[^"]+)"', text)
    if m:
        found.append(("postgres_conn", m.group(1)))
    return found

def main():
    file_text = (
        'APP_NAME=shadowforge\n'
        'SECRET_TYPE="Database Connection String"\n'
        'SECRET_STATUS="active"\n'
        'LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"\n'
        'FEATURE_CAPTURE=true\n'
        'REQUEST_TIMEOUT=30\n'
    )

    secrets = find_secrets(file_text)
    if not secrets:
        print("[NOT_FOUND]")
        return

    for kind, value in secrets:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_conn_str(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")