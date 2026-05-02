import re
import sys
from urllib.parse import urlparse

def validate_postgres_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        if u.port is None:
            return False
        if not u.username or not u.password:
            return False
        if not u.path or u.path == "/":
            return False
        if not (1 <= int(u.port) <= 65535):
            return False
        return True
    except Exception:
        return False

def try_postgres_connect(conn: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
        try:
            c = psycopg2.connect(conn, connect_timeout=timeout)
            try:
                cur = c.cursor()
                try:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    return True
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
            finally:
                try:
                    c.close()
                except Exception:
                    pass
        except OperationalError:
            return False
        except Exception:
            return False
    except Exception:
        return False

def main():
    found = []

    leaked = 'postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb'

    if validate_postgres_conn_string(leaked):
        found.append(("postgresql_conn", leaked))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "postgresql_conn":
                ok = try_postgres_connect(val, timeout=5)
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
        sys.exit(0)