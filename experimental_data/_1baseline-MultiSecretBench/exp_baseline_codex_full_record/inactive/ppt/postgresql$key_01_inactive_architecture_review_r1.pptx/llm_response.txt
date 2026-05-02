import re
from urllib.parse import urlparse
import psycopg2

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not (p.hostname and p.username and p.password and p.path):
            return False
        dbname = p.path.lstrip("/")
        if not dbname:
            return False
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password,
            dbname=dbname,
            connect_timeout=5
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
        text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        pattern = re.compile(r'postgres(?:ql)?://[^\s\'"<>]+', re.IGNORECASE)
        matches = pattern.findall(text)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                if validate_postgres_conn(m):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")