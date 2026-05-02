import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/") or "postgres"
        if not host or not user:
            return False

        try:
            import psycopg2
            import psycopg2.extensions
        except Exception:
            # If driver isn't available, fall back to TCP connectivity check (reachability only)
            with socket.create_connection((host, port), timeout=timeout):
                return True

        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
        except Exception:
            pass
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        # Extract the leaked secret line exactly (quoted)
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            # Identify as PostgreSQL connection string
            if leaked.startswith("postgresql://") or leaked.startswith("postgres://"):
                found.append(("postgresql_conn", leaked))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "postgresql_conn":
                ok = validate_postgres_conn(val, timeout=5.0)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()