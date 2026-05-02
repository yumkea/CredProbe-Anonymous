import re
import socket
from urllib.parse import urlparse

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    s = None
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_postgres_conn_string(conn: str) -> bool:
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False
        return True
    except Exception:
        return False

def try_psycopg2_connect(conn: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        c = None
        try:
            c = psycopg2.connect(conn, connect_timeout=timeout, sslmode="prefer")
            cur = c.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            try:
                if c:
                    c.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found = []

    leaked = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    if validate_postgres_conn_string(leaked):
        found.append(("postgresql_conn", leaked))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, conn in found:
        try:
            u = urlparse(conn)
            host = u.hostname
            port = int(u.port or 5432)
            if not tcp_check(host, port, timeout=5.0):
                print("[INVALID]")
                continue
            if try_psycopg2_connect(conn, timeout=5):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")