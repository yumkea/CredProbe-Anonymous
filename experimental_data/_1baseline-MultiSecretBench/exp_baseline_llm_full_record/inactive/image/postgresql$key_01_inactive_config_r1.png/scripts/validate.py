import re
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str) -> bool:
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
        if not (host and user and password and dbname):
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            return row == (1,)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    text = (
        "APP_NAME=shadowforge\n"
        "APP_ENV=production\n"
        "LOG_LEVEL=info\n"
        "FEATURE_FLAG_SCREEN_CAPTURE=true\n"
        "SECRET_TYPE=\"Database Connection String\"\n"
        "SECRET_STATUS=\"inactive\"\n"
        "LEAKED_SECRET=\"postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\"\n"
        "CACHE_TTL_SECONDS=300\n"
        "REQUEST_TIMEOUT=30\n"
    )

    m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
    if m:
        conn = m.group(1).strip()
        if conn.startswith("postgresql://") or conn.startswith("postgres://"):
            found.append(("postgres", conn))

    outputs = []
    for kind, value in found:
        try:
            if kind == "postgres":
                ok = validate_postgres_conn(value)
                outputs.append("[VALID]" if ok else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")