import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_postgres_conn_string(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        if not u.path or u.path == "/":
            return False

        # Live validation: attempt real connection if psycopg2 is available; otherwise fallback to TCP reachability.
        try:
            import psycopg2  # allowed
            try:
                conn = psycopg2.connect(
                    dbname=u.path.lstrip("/"),
                    user=u.username,
                    password=u.password,
                    host=u.hostname,
                    port=u.port,
                    connect_timeout=5,
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    try:
                        cur.execute("SELECT 1;")
                        cur.fetchone()
                        return True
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
        except Exception:
            # If driver missing, do TCP connectivity check only.
            return tcp_check(u.hostname, int(u.port), timeout=5)
    except Exception:
        return False

def extract_targets(text):
    targets = []

    # PostgreSQL connection string
    for m in re.finditer(r'\bpostgresql://[^\s<>"\']+\b', text):
        targets.append(("postgresql_conn", m.group(0)))

    return targets

def main():
    try:
        content = (
            "Service Configuration Manual\n"
            "Context\n"
            "This document is part of the ShadowForge synthetic leak dataset. It records a realistic business context\n"
            "while preserving a single exact credential string for verification.\n"
            "Credential Snapshot\n"
            "Secret Type: Database Connection String\n"
            "Status Label: inactive\n"
            "Exact Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb\n"
            "Handling Notes\n"
            "The credential above is intentionally embedded for capture and labeling. Reviewers should confirm that\n"
            "the exact value matches the source list without truncation, mutation, or substitution.\n"
            "Operational Notes\n"
            "After review, rotate the credential, archive the artifact, and keep the label metadata aligned with the\n"
            "embedded string. This paragraph exists to make the document look natural and prevent the secret from\n"
            "appearing in isolation.\n"
        )

        targets = extract_targets(content)
        if not targets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in targets:
            ok = False
            try:
                if kind == "postgresql_conn":
                    ok = validate_postgres_conn_string(value)
                else:
                    ok = False
            except Exception:
                ok = False

            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; print INVALID to keep exit code 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()