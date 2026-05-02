import sys
import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    try:
        if not isinstance(conn, str) or not conn:
            return False
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port if u.port is not None else 5432
        if not (1 <= int(port) <= 65535):
            return False
        user = unquote(u.username) if u.username else ""
        pwd = unquote(u.password) if u.password else ""
        dbname = u.path.lstrip("/")
        if not user or not pwd or not dbname:
            return False

        try:
            import psycopg2
            import psycopg2.errors
        except Exception:
            return False

        try:
            conn_obj = psycopg2.connect(
                host=u.hostname,
                port=int(port),
                user=user,
                password=pwd,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn_obj.cursor()
                cur.execute("SELECT 1")
                row = cur.fetchone()
                cur.close()
                conn_obj.close()
                return row == (1,)
            except Exception:
                try:
                    conn_obj.close()
                except Exception:
                    pass
                return False
        except Exception:
            return False
    except Exception:
        return False

def main():
    secrets = []

    leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    if isinstance(leaked_secret, str):
        s = leaked_secret.strip()
        if re.search(r'(?i)\bpostgres(?:ql)?://', s):
            secrets.append(("postgres_conn", s))

    if not secrets:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in secrets:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres_conn_string(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass