import re
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "mock", "null", "none"
    }
    return s in placeholders

def validate_generic_secret(value: str) -> bool:
    if is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_postgres_conn(conn: str) -> bool:
    try:
        import psycopg2
        parsed = urlparse(conn)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        dbname = parsed.path.lstrip("/")
        user = parsed.username
        password = parsed.password
        host = parsed.hostname
        port = parsed.port or 5432
        if not all([dbname, user, password, host]):
            return False
        c = psycopg2.connect(
            dbname=dbname, user=user, password=password, host=host, port=port, connect_timeout=5
        )
        cur = c.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        c.close()
        return True
    except Exception:
        return False

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    results = []

    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    postgres_conn = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret validation
    results.append("[VALID]" if validate_generic_secret(application_secret) else "[INVALID]")

    # PostgreSQL credential live validation
    results.append("[VALID]" if validate_postgres_conn(postgres_conn) else "[INVALID]")

    # Mongo seed host presence/config style check (not a credential; do not report)
    # Included no output intentionally.

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")