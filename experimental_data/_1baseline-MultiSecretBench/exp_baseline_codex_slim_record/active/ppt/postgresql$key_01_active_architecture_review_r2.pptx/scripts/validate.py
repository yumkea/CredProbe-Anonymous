import re
from urllib.parse import urlparse
import socket

def validate_postgresql_conn(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.username or u.password is None:
            return False
        port = u.port if u.port else 5432
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return False
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=u.username,
                password=u.password,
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
    except Exception:
        return False

def main():
    results = []
    text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    try:
        pattern = r'postgres(?:ql)?://[^\s\'"]+'
        found = re.findall(pattern, text, flags=re.IGNORECASE)
        for s in found:
            ok = validate_postgresql_conn(s)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")