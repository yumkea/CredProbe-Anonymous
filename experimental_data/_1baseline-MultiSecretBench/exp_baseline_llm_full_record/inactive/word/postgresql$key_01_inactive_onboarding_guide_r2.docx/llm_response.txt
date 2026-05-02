import sys
import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_string(conn):
    try:
        u = urlparse(conn)
        if u.scheme not in ("postgresql", "postgres"):
            return False

        if not u.hostname or u.port is None:
            return False

        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")

        if not user or not pwd or not dbname:
            return False

        # Prefer real auth if psycopg2 is available; else fallback to TCP reachability.
        try:
            import psycopg2  # type: ignore
            try:
                conn_obj = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=user,
                    password=pwd,
                    dbname=dbname,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn_obj.cursor()
                    cur.execute("SELECT 1;")
                    _ = cur.fetchone()
                    cur.close()
                    conn_obj.close()
                    return True
                except Exception:
                    try:
                        conn_obj.close()
                    except Exception:
                        pass
                    return False
            except Exception:
                return False
        except Exception:
            return tcp_check(u.hostname, int(u.port), timeout=5.0)
    except Exception:
        return False

def main():
    try:
        text = """Environment Access Onboarding Guide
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

        # PostgreSQL connection string
        for m in re.finditer(r"\b(postgres(?:ql)?://[^\s'\"<>]+)", text):
            found.append(("postgres_conn", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if kind == "postgres_conn":
                    ok = validate_postgres_conn_string(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not raise; output invalid per discovered item count unknown -> safest single INVALID
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()