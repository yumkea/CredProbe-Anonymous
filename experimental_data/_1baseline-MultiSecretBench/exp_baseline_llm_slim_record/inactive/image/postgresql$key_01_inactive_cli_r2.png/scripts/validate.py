import re
import socket
from urllib.parse import urlparse

FILE_TEXT = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_connstr(connstr):
    try:
        u = urlparse(connstr)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None:
            return False

        try:
            import psycopg2
            try:
                conn = psycopg2.connect(connstr, connect_timeout=5)
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1")
                    _ = cur.fetchone()
                    cur.close()
                    conn.close()
                    return True
                except Exception:
                    try:
                        conn.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                return False
        except Exception:
            return tcp_reachable(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def extract_postgres_connstrings(text):
    results = []
    for m in re.finditer(r'(?i)\b(postgresql|postgres)://[^\s\'"]+', text):
        s = m.group(0).strip().rstrip(").,;")
        results.append(s)
    return results

def main():
    try:
        found = []

        for cs in extract_postgres_connstrings(FILE_TEXT):
            found.append(("postgres_connstr", cs))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            if kind == "postgres_connstr":
                ok = validate_postgres_connstr(value)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()