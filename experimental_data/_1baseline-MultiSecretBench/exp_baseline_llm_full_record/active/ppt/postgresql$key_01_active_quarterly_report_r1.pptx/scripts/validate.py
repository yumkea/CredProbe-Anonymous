import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgres", "postgresql"):
        return False
    host = u.hostname
    port = u.port or 5432
    user = unquote(u.username or "")
    password = unquote(u.password or "")
    dbname = (u.path or "").lstrip("/")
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
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    findings = []

    content = """Quarterly Report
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

    m = re.search(r'\b(postgresql://[^\s"<>]+|postgres://[^\s"<>]+)\b', content)
    if m:
        conn = m.group(1)
        findings.append(("postgresql_conn", conn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "postgresql_conn":
                ok = validate_postgres_conn(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()