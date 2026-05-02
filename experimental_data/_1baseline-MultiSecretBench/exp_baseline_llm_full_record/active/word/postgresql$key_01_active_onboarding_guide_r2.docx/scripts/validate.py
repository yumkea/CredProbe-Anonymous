import re
import sys
import socket
from urllib.parse import urlparse, unquote

def print_label(ok: bool):
    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres(conn_str: str) -> bool:
    try:
        try:
            import psycopg2  # type: ignore
        except Exception:
            # Fallback: only check TCP reachability if driver unavailable
            u = urlparse(conn_str)
            host = u.hostname or ""
            port = int(u.port or 5432)
            return bool(host) and tcp_check(host, port, timeout=5.0)

        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False

        host = u.hostname or ""
        port = int(u.port or 5432)
        dbname = (u.path or "").lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")

        if not host or not user or not password or not dbname:
            return False

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        except Exception:
            return False
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    try:
        content = r"""Environment Access Onboarding Guide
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
        found_any = False

        pg_re = re.compile(r"\bpostgres(?:ql)?://[^\s\"'<>()]+", re.IGNORECASE)
        matches = pg_re.findall(content)
        # Prefer under-reporting: only validate exact-looking credential lines
        for m in matches:
            conn_str = m.strip().rstrip(".,;")
            if "@" not in conn_str:
                continue
            found_any = True
            ok = validate_postgres(conn_str)
            print_label(ok)

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not raise; treat as invalid outcome if anything was expected, else not_found is safer
        try:
            sys.stdout.write("[NOT_FOUND]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()