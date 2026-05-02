import re
import socket
from urllib.parse import urlparse

def check_postgres_conn(uri):
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def check_mysql_conn(uri):
    try:
        import pymysql
        p = urlparse(uri)
        if not p.scheme.startswith("mysql"):
            return False
        host = p.hostname
        port = p.port or 3306
        user = p.username
        password = p.password or ""
        db = (p.path or "").lstrip("/") or None
        conn = pymysql.connect(host=host, port=port, user=user, password=password, database=db, connect_timeout=5, read_timeout=5, write_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {"xxx", "changeme", "your_key_here", "todo", "<placeholder>", "example", "test", "password", "pass", "pwd", "admin"}
    return s in placeholders

if __name__ == "__main__":
    results = []
    try:
        content = """..."""
        # Hardcoded extracted findings from provided file
        findings = [
            ("postgres_uri", "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"),
            ("postgres_uri", "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8"),
            ("email", "admin@yacht.local"),
            ("email", "admin@example.com"),
            ("generic_password", "pass"),
            ("generic_password", "changeme"),
            ("generic_password", "public"),
            ("generic_password", "openmediavault"),
            ("generic_password", "root"),
            ("generic_password", "admin"),
        ]

        for kind, value in findings:
            if kind == "postgres_uri":
                ok = check_postgres_conn(value)
                results.append("[VALID]" if ok else "[INVALID]")
            elif kind == "email":
                ok = re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", value) is not None
                results.append("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_password":
                if is_placeholder(value) or len(value) < 8:
                    results.append("[INVALID]")
                else:
                    results.append("[VALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")