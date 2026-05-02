import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2  # type: ignore
        import psycopg2.extensions  # type: ignore
        dsn = conn_str
        conn = psycopg2.connect(dsn=dsn, connect_timeout=int(timeout))
        try:
            conn.set_session(readonly=True, autocommit=True)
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

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def is_postgresql_url(s: str) -> bool:
    try:
        u = urlparse(s)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path:
            return False
        if u.username is None or u.password is None:
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    # Embedded credential from provided file content (must not read files)
    pg_conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    if is_postgresql_url(pg_conn):
        findings.append(("postgresql", pg_conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgresql":
                # Live validation: try actual DB login; if driver missing or connect fails => INVALID
                ok = validate_postgres_conn(value, timeout=5.0)
                if ok:
                    print("[VALID]")
                else:
                    # Optional reachability check doesn't change label to VALID (auth still unknown),
                    # but we still keep INVALID if we can't truly validate.
                    try:
                        u = urlparse(value)
                        _ = tcp_reachable(u.hostname, int(u.port), timeout=5.0)
                    except Exception:
                        pass
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()