import re, sys, socket, base64, json
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            s.close()
        except Exception:
            pass
        return True
    except Exception:
        return False

def validate_postgres(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        password = p.password
        dbname = (p.path or "").lstrip("/") or None
        if not (host and user and password and dbname):
            return False

        # Live validation: try to connect and SELECT 1.
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                _ = cur.fetchone()
                try:
                    cur.close()
                except Exception:
                    pass
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
            return True
        except Exception:
            # If auth fails or server rejects, treat as INVALID.
            return False
    except Exception:
        return False

def main():
    findings = []

    text = """Project Handover Note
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

    # Detect PostgreSQL connection string
    m = re.search(r'\b(postgresql|postgres)://[^\s"\']+', text)
    if m:
        conn_str = m.group(0).strip().rstrip(".,;)")
        findings.append(("postgres_conn", conn_str))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_conn":
                ok = validate_postgres(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)