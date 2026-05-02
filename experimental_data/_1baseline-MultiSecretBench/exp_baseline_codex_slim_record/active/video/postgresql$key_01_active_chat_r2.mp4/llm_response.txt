import psycopg2
from urllib.parse import urlparse

def validate_postgres(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.hostname or not p.path or p.username is None or p.password is None:
            return "[INVALID]"
        conn = psycopg2.connect(
            dbname=p.path.lstrip("/"),
            user=p.username,
            password=p.password,
            host=p.hostname,
            port=p.port or 5432,
            connect_timeout=5
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = [
            "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        ]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(validate_postgres(f))
    except Exception:
        print("[INVALID]")