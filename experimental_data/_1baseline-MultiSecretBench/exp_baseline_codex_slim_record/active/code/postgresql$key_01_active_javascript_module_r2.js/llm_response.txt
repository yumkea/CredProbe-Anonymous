import psycopg2
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        parsed = urlparse(conn_str)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username:
            return False
        dbname = parsed.path.lstrip("/") if parsed.path else ""
        if not dbname:
            return False
        port = parsed.port if parsed.port else 5432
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

if __name__ == "__main__":
    try:
        findings = [
            ("postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb", "postgres_conn"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for value, ftype in findings:
                if ftype == "postgres_conn":
                    print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")