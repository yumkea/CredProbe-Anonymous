import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str):
    # Live validation per spec: use psycopg2 to connect and SELECT 1
    try:
        import psycopg2
    except Exception:
        # Cannot validate live without driver; treat as invalid rather than crashing
        return False

    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not user or password is None or not dbname:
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
    found_any = False

    # Extracted from provided file content (hardcoded literal)
    leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Detect: PostgreSQL connection string
    if isinstance(leaked_secret, str) and re.search(r'^(postgresql|postgres)://', leaked_secret.strip(), re.IGNORECASE):
        found_any = True
        try:
            # Optional quick pre-check: host:port reachability (not sufficient for VALID)
            u = urlparse(leaked_secret)
            host = u.hostname
            port = u.port or 5432
            _ = tcp_check(host, port, timeout=5.0) if host and port else False

            ok = validate_postgres_conn_str(leaked_secret)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid result when something was attempted,
        # otherwise not found.
        print("[INVALID]")