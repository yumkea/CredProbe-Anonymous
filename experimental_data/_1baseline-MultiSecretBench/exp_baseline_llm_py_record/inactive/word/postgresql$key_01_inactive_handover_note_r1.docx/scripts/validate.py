import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = """Project Handover Note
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

def tcp_reachable(host, port, timeout=5.0):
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

def validate_postgres_connstring(connstr):
    try:
        u = urlparse(connstr)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        username = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not username or not password or not dbname:
            return False

        try:
            import psycopg2
        except Exception:
            return False

        conn = None
        try:
            conn = psycopg2.connect(connstr, connect_timeout=5)
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            _ = cur.fetchone()
            try:
                cur.close()
            except Exception:
                pass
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

def find_postgres_urls(text):
    # Conservative: look for postgresql://... patterns up to whitespace
    pat = re.compile(r'\bpostgres(?:ql)?://[^\s"\'<>]+', re.IGNORECASE)
    return list(dict.fromkeys(pat.findall(text)))

def main():
    results = []
    try:
        pg_urls = find_postgres_urls(CONTENT)
        for url in pg_urls:
            # Live validation via actual DB connect as required
            ok = validate_postgres_connstring(url)
            results.append("[VALID]" if ok else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong but only if something was detected.
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()