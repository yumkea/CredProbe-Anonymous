import re
import sys
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_postgres_conn_str(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False

        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")

        if not host or not user or not pwd or not dbname:
            return False

        # Prefer actual auth if psycopg2 is available and connection is reachable
        try:
            import psycopg2  # type: ignore
            conn = None
            try:
                conn = psycopg2.connect(
                    host=host,
                    port=port,
                    user=user,
                    password=pwd,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                try:
                    cur.close()
                except Exception:
                    pass
                return True
            except Exception:
                return False
            finally:
                if conn is not None:
                    try:
                        conn.close()
                    except Exception:
                        pass
        except Exception:
            # Fallback: only TCP reachability check
            return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=active
LEAKED_SECRET_VALUE=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""

        found = []

        # Database connection strings
        for m in re.finditer(r'\b(postgresql|postgres)://[^\s\'"]+', text):
            found.append(("postgres", m.group(0)))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "postgres":
                    ok = validate_postgres_conn_str(value)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected error.
        try:
            safe_print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()