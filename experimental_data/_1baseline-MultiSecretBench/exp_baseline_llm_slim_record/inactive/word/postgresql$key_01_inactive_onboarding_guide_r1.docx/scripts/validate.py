import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None

FILE_TEXT = """Environment Access Onboarding Guide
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

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your-api-key-here", "yourapikeyhere",
    "your_token_here", "yourtokenhere", "yourpassword", "password", "passwd",
    "secret", "token", "apikey", "api_key", "test", "example", "todo", "tbd",
    "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    low = v.lower()
    if low in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[xX\*]{4,}", v):
        return True
    if "your_" in low or "your-" in low:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = unquote(u.username) if u.username else ""
        password = unquote(u.password) if u.password else ""
        if not host or not user or password is None:
            return False
        if is_placeholder(user) or is_placeholder(password):
            return False

        if psycopg2 is None:
            return False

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
            conn.autocommit = True
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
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
    outputs = []

    # Detect PostgreSQL connection strings
    pg_candidates = set(re.findall(r"\bpostgres(?:ql)?://[^\s'\"<>]+", FILE_TEXT))
    for conn_str in sorted(pg_candidates):
        try:
            ok = validate_postgres_conn(conn_str)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if unexpected failure occurs, output INVALID once and exit 0.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)