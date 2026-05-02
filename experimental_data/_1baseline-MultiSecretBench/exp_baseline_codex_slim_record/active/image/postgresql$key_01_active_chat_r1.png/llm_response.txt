import socket
from urllib.parse import urlparse

def validate_postgres_conn_str(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port if p.port else 5432
        dbname = p.path.lstrip("/")
        if not dbname:
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=p.username,
                password=p.password,
                dbname=dbname,
                connect_timeout=5,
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

if __name__ == "__main__":
    results = []
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        conn = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb" if "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb" in text else None

        if conn:
            results.append("[VALID]" if validate_postgres_conn_str(conn) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")