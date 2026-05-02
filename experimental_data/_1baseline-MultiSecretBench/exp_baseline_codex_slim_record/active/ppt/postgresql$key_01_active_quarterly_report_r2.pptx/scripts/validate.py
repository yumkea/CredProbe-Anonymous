import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname=p.path.lstrip("/"),
                user=p.username,
                password=p.password,
                host=p.hostname,
                port=p.port,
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
        text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', text, flags=re.IGNORECASE)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            ok = validate_postgres_conn(m)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()