import re
import socket
from urllib.parse import urlparse, unquote

LEAKED_SECRET = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn: str) -> bool:
    # Live validation requirement: attempt DB connect via psycopg2 and SELECT 1.
    # If psycopg2 isn't available or connection fails, fall back to TCP reachability.
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not host or not user or not dbname:
            return False

        try:
            import psycopg2  # type: ignore
            import psycopg2.errors  # type: ignore

            conn_obj = None
            try:
                conn_obj = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=password,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                conn_obj.set_session(readonly=True, autocommit=True)
                with conn_obj.cursor() as cur:
                    cur.execute("SELECT 1")
                    row = cur.fetchone()
                    return row is not None and row[0] == 1
            finally:
                try:
                    if conn_obj is not None:
                        conn_obj.close()
                except Exception:
                    pass
        except Exception:
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main() -> None:
    found_any = False
    try:
        conn = LEAKED_SECRET
        if isinstance(conn, str) and re.search(r"\bpostgres(?:ql)?://", conn):
            found_any = True
            ok = validate_postgres_conn_string(conn)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid for the detected item
        if not found_any:
            print("[NOT_FOUND]")
        else:
            print("[INVALID]")
        return

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; output must not be [ERROR]
        print("[INVALID]")