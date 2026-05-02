import re, sys, socket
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
        import psycopg2  # type: ignore
    except Exception:
        # Fall back to reachability if driver unavailable
        u = urlparse(conn_str)
        host = u.hostname
        port = u.port or 5432
        return tcp_check(host, port)

    try:
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            _ = cur.fetchone()
            cur.close()
            conn.close()
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return False
        return True
    except Exception:
        return False

def main():
    found = []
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

    # Detect PostgreSQL connection string(s)
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s<>"\'\]]+', text, flags=re.IGNORECASE):
        found.append(("postgres", m.group(0)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "postgres":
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
        # Must exit 0, do not print [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)