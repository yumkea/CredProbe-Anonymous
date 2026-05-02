import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        import psycopg2
        p = urlparse(conn_str)
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port or 5432,
            user=p.username,
            password=p.password,
            dbname=(p.path or "").lstrip("/"),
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

def main():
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
    try:
        found = []
        pattern = re.compile(r'postgres(?:ql)?://[^\s\'"<>]+', re.IGNORECASE)
        matches = pattern.findall(text)
        for m in matches:
            found.append(("postgres", m))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "postgres":
                print(validate_postgres_conn(val))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()