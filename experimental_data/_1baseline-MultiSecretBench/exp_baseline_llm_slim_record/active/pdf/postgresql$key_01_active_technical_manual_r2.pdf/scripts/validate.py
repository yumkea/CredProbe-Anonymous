import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgresql_conn(conn_str: str) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgresql", "postgres"):
        return False
    if not u.hostname or not u.port or not u.username or u.password is None:
        return False
    try:
        import psycopg2
        conn = psycopg2.connect(
            dbname=(u.path or "").lstrip("/") or None,
            user=unquote(u.username),
            password=unquote(u.password),
            host=u.hostname,
            port=int(u.port),
            connect_timeout=5,
            sslmode="prefer",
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

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found = []

    text = """Service Configuration Manual
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context
while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that
the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the
embedded string. This paragraph exists to make the document look natural and prevent the secret from
appearing in isolation.
"""

    m = re.search(r'\bpostgres(?:ql)?://[^\s<>"\']+', text)
    if m:
        found.append(("postgresql_conn", m.group(0)))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        if typ == "postgresql_conn":
            ok = validate_postgresql_conn(val)
            if ok:
                print("[VALID]")
            else:
                u = urlparse(val)
                host = u.hostname
                port = u.port or 5432
                if host and tcp_reachable(host, int(port), timeout=5.0):
                    print("[INVALID]")
                else:
                    print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")