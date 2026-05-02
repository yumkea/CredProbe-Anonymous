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

def validate_postgres_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or u.port is None:
            return False
        if u.username is None or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False
        return True
    except Exception:
        return False

def validate_postgres_live(conn):
    # Per instructions: attempt psycopg2 connect and run SELECT 1
    try:
        import psycopg2
        u = urlparse(conn)
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False
        connect_timeout = 5
        sslmode = "prefer"
        conn_obj = psycopg2.connect(
            dbname=dbname,
            user=u.username,
            password=u.password,
            host=u.hostname,
            port=u.port,
            connect_timeout=connect_timeout,
            sslmode=sslmode,
        )
        try:
            conn_obj.set_session(readonly=True, autocommit=True)
        except Exception:
            try:
                conn_obj.autocommit = True
            except Exception:
                pass
        cur = conn_obj.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        cur.close()
        conn_obj.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""

        m = re.search(r"LEAKED_SECRET_VALUE=(postgres(?:ql)?://\S+)", text)
        if m:
            conn = m.group(1).strip()
            findings.append(("postgres_conn", conn))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in findings:
            if kind == "postgres_conn":
                if not validate_postgres_conn_string(value):
                    sys.stdout.write("[INVALID]\n")
                    continue

                # Optional quick reachability check; still require real DB auth for VALID.
                u = urlparse(value)
                if not tcp_check(u.hostname, u.port, timeout=5):
                    sys.stdout.write("[INVALID]\n")
                    continue

                if validate_postgres_live(value):
                    sys.stdout.write("[VALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()