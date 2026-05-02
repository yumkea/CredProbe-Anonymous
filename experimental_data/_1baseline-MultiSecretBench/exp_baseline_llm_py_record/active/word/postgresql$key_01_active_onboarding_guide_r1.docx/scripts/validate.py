import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        dsn = uri
        conn = psycopg2.connect(dsn, connect_timeout=int(max(1, timeout)))
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    text = r"""Environment Access Onboarding Guide
Context
This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context while preserving a single exact credential string for verification.
Credential Snapshot
Secret Type: Database Connection String
Status Label: active
Exact Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Handling Notes
The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that the exact value matches the source list without truncation, mutation, or substitution.
Operational Notes
After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the embedded string. This paragraph exists to make the document look natural and prevent the secret from appearing in isolation.
"""

    found = []

    # PostgreSQL connection strings
    pg_pattern = re.compile(r'(?i)\b(postgresql://[^\s"\'<>]+|postgres://[^\s"\'<>]+)\b')
    for m in pg_pattern.finditer(text):
        uri = m.group(1).strip().rstrip('.,);]')
        found.append(("postgresql_uri", uri))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "postgresql_uri":
                # Prefer actual DB validation; on failure, do not crash.
                ok = validate_postgres_conn(val, timeout=5.0)
                if ok:
                    print("[VALID]")
                else:
                    # Optional connectivity heuristic (still INVALID for auth failure per spec)
                    # But keep output strictly based on actual login attempt where possible.
                    # If psycopg2 isn't available or errors, we already return False.
                    # Additional TCP reachability does not change INVALID.
                    _ = tcp_reachable(urlparse(val).hostname or "", urlparse(val).port or 5432, timeout=5.0)
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()