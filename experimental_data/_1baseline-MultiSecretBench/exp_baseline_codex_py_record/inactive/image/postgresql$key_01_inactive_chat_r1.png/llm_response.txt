import re
from urllib.parse import urlparse, unquote
import socket

def validate_postgres_conn(conn_str, timeout=5):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = unquote(p.username) if p.username else ""
        password = unquote(p.password) if p.password else ""
        dbname = p.path.lstrip("/") if p.path else ""
        if not (host and user and password and dbname):
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=timeout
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
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    try:
        found = []
        postgres_pattern = re.compile(r'postgres(?:ql)?://[^\s\'"<>]+', re.IGNORECASE)
        for m in postgres_pattern.finditer(text):
            found.append(("postgres", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "postgres":
                ok = validate_postgres_conn(value, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()