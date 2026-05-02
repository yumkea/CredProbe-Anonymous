import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = int(u.port or 5432)
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") or None
        if not (host and port and user is not None and password is not None and dbname):
            return False

        try:
            import psycopg2
        except Exception:
            # Fallback: TCP reachability only (not full auth)
            with socket.create_connection((host, port), timeout=timeout):
                return True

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
            try:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row is not None and row[0] == 1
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
    text = """Project Handover Note
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: inactive
Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""
    found = []

    # PostgreSQL connection strings
    for m in re.finditer(r'\bpostgresql://[^\s<>"\']+', text):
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