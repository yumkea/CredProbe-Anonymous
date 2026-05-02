import sys
import re
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


CONTENT = r"""Project Handover Note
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


def safe_print(label: str):
    sys.stdout.write(label + "\n")


def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_conn(uri: str) -> str:
    # Try psycopg2 SELECT 1; on any exception return INVALID
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not (host and user is not None and password is not None and dbname):
            return "[INVALID]"

        if psycopg2 is None:
            # Fallback: only check TCP reachability (best-effort)
            return "[VALID]" if tcp_check(host, int(port), timeout=5.0) else "[INVALID]"

        conn = None
        try:
            conn = psycopg2.connect(
                host=host,
                port=int(port),
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=5,
                sslmode="prefer",
            )
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            return "[VALID]"
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"


def extract_postgres_uris(text: str):
    # Avoid trailing punctuation; accept typical URL-safe chars
    pattern = re.compile(r"\bpostgres(?:ql)?://[^\s\"\'<>]+", re.IGNORECASE)
    found = []
    for m in pattern.finditer(text):
        uri = m.group(0).strip().rstrip(").,;]")
        if uri.lower().startswith(("postgresql://", "postgres://")):
            found.append(uri)
    # De-dup preserving order
    seen = set()
    out = []
    for x in found:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def main():
    try:
        targets = []
        pg_uris = extract_postgres_uris(CONTENT)
        for uri in pg_uris:
            targets.append(("postgres_uri", uri))

        if not targets:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in targets:
            if kind == "postgres_uri":
                safe_print(validate_postgres_conn(value))
            else:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, still exit 0 and mark invalid for the single item or not_found if none
        try:
            safe_print("[INVALID]")
        except Exception:
            pass


if __name__ == "__main__":
    main()