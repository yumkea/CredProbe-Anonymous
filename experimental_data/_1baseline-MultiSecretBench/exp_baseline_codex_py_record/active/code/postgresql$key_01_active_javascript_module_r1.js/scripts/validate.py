import psycopg2
from urllib.parse import urlparse

def validate_postgres(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        dbname = (parsed.path or "").lstrip("/")
        if not dbname:
            return False
        port = parsed.port or 5432
        conn = psycopg2.connect(
            host=parsed.hostname,
            port=port,
            user=parsed.username,
            password=parsed.password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(("postgresql", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "postgresql":
                    print("[VALID]" if validate_postgres(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")