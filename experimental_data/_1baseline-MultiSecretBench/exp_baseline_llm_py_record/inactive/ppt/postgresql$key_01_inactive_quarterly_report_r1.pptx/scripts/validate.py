import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None

CRED = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return False

        # Live validation: real DB auth if psycopg2 available; otherwise TCP reachability only.
        if psycopg2 is not None:
            conn = None
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=user,
                    password=pwd,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                cur = conn.cursor()
                cur.execute("SELECT 1;")
                cur.fetchone()
                cur.close()
                conn.close()
                return True
            except Exception:
                try:
                    if conn is not None:
                        conn.close()
                except Exception:
                    pass
                return False
        else:
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def main():
    try:
        found = []
        if re.search(r"\bpostgres(?:ql)?://", CRED):
            found.append(("postgres", CRED))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "postgres":
                ok = validate_postgres(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for safety and exit 0.
        print("[INVALID]")

if __name__ == "__main__":
    main()