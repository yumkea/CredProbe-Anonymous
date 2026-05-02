import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.port or not p.path:
        return False
    user = unquote(p.username or "")
    pwd = unquote(p.password or "")
    dbname = (p.path or "").lstrip("/")
    if not user or not pwd or not dbname:
        return False

    try:
        import psycopg2
        conn = psycopg2.connect(
            host=p.hostname,
            port=p.port,
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=int(timeout),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row == (1,)
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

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
Ensure metadata labels match the embedded credential.
"""
    found = []

    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"<>]+', text, flags=re.IGNORECASE):
        found.append(m.group(0))

    if not found:
        print("[NOT_FOUND]")
        return

    for uri in found:
        try:
            ok = validate_postgres_conn(uri, timeout=5.0)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")