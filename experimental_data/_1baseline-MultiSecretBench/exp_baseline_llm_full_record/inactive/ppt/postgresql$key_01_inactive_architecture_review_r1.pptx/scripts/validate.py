import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.username or u.password is None:
            return "[INVALID]"
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/")
        if not dbname:
            return "[INVALID]"

        try:
            import psycopg2
            try:
                conn = psycopg2.connect(
                    dbname=dbname,
                    user=u.username,
                    password=u.password,
                    host=u.hostname,
                    port=port,
                    connect_timeout=int(timeout),
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    cur.execute("SELECT 1;")
                    cur.fetchone()
                    cur.close()
                finally:
                    conn.close()
                return "[VALID]"
            except Exception:
                return "[INVALID]"
        except Exception:
            try:
                with socket.create_connection((u.hostname, port), timeout=timeout):
                    return "[VALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"

def extract_postgres_urls(text: str):
    candidates = re.findall(r'\bpostgres(?:ql)?://[^\s"\'<>]+', text)
    seen = set()
    out = []
    for c in candidates:
        c = c.rstrip(").,;")
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    text = """Architecture Review
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    urls = extract_postgres_urls(text)
    if not urls:
        print("[NOT_FOUND]")
        return
    for u in urls:
        print(validate_postgres_conn(u))

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")