import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(uri: str) -> bool:
    try:
        import psycopg2  # type: ignore
    except Exception:
        # If driver unavailable, fall back to TCP reachability only
        try:
            u = urlparse(uri)
            if u.scheme not in ("postgresql", "postgres"):
                return False
            host = u.hostname
            port = int(u.port or 5432)
            if not host:
                return False
            return tcp_check(host, port, timeout=5.0)
        except Exception:
            return False

    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = int(u.port or 5432)
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not user or password is None:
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
            conn.autocommit = True
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row is not None and row[0] == 1
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    # Embedded extracted value(s) from provided file content
    leaked_secret = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    found_any = False

    try:
        # Detect PostgreSQL connection string
        if re.search(r"\bpostgres(?:ql)?://", leaked_secret):
            found_any = True
            ok = validate_postgres_conn(leaked_secret)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        found_any = True
        print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        print("[INVALID]")