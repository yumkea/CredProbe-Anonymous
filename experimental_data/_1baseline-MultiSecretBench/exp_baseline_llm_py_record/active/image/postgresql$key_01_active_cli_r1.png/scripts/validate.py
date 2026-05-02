import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username:
            return False
        # Live validation per constraints: use psycopg2 if available; else TCP reachability
        try:
            import psycopg2
            import psycopg2.errors  # noqa: F401
            try:
                dbname = (u.path or "").lstrip("/") or "postgres"
                conn_obj = psycopg2.connect(
                    dbname=dbname,
                    user=u.username,
                    password=u.password or "",
                    host=u.hostname,
                    port=u.port,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn_obj.cursor()
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    cur.close()
                    conn_obj.close()
                    return True
                except Exception:
                    try:
                        conn_obj.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                return False
        except Exception:
            # Fallback: reachability only
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def extract_postgres_conn_strings(text):
    pat = re.compile(r'\bpostgres(?:ql)?://[^\s"\'`<>]+', re.IGNORECASE)
    return list(dict.fromkeys(pat.findall(text)))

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
        found_any = False

        pg_conns = extract_postgres_conn_strings(text)
        for conn in pg_conns:
            found_any = True
            ok = validate_postgres_conn_str(conn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; choose INVALID as safest output
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()