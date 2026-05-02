import re
import sys
from urllib.parse import urlparse, unquote

import psycopg2


def validate_postgres_conn(conn_str: str, timeout: int = 5) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgresql", "postgres"):
        return False
    if not u.hostname or not u.path or u.path == "/":
        return False
    dbname = u.path.lstrip("/")
    user = unquote(u.username or "")
    password = unquote(u.password or "")
    port = u.port or 5432
    try:
        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row is not None and row[0] == 1
        finally:
            conn.close()
    except Exception:
        return False


def main():
    # Embedded content-derived secret (do not print it)
    leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    found_any = False
    outputs = []

    try:
        if re.search(r"\bpostgres(?:ql)?://", leaked_secret):
            found_any = True
            ok = validate_postgres_conn(leaked_secret, timeout=5)
            outputs.append("[VALID]" if ok else "[INVALID]")
    except Exception:
        found_any = True
        outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
    else:
        sys.stdout.write("\n".join(outputs) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something unexpected happens.
        # If nothing was found, still report NOT_FOUND.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass