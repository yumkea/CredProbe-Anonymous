import re
import socket
from urllib.parse import urlparse

def validate_postgresql_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=p.port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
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
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        found = re.findall(r'postgres(?:ql)?://[^\s]+', text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
            return
        for conn in found:
            ok = validate_postgresql_conn(conn)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()