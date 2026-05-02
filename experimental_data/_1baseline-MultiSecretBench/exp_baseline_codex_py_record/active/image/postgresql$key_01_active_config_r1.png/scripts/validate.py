import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        dbname = p.path.lstrip("/")
        if not dbname:
            return False

        # First, lightweight TCP reachability check with timeout
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
        except Exception:
            return False

        # Then attempt real PostgreSQL auth if psycopg2 available
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            findings.append(("postgres", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()