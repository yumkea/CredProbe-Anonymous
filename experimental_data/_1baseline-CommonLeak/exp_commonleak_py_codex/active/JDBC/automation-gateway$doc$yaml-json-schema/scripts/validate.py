import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri):
    try:
        import psycopg2
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        dbname = (p.path or "").lstrip("/")
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_email(email):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email) is not None

def main():
    findings = []

    postgres_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(validate_postgres_conn(postgres_uri))

    host = "219.223.206.186"
    # Not printed; just minimal additional strictness check that endpoint format is host-like/IP
    try:
        socket.inet_aton(host)
        findings.append(True)
    except Exception:
        findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")