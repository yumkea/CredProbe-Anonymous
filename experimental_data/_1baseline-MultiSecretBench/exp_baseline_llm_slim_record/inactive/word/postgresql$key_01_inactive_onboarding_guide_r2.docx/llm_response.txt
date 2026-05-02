import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None

FILE_TEXT = r"""Environment Access Onboarding Guide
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

def safe_print(label: str) -> None:
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    sys.stdout.write(label + "\n")

def find_postgres_uris(text: str):
    # Prefer under-reporting: only accept plausible postgres URI with user:pass@host[:port]/db
    pat = re.compile(r'\bpostgres(?:ql)?://[^\s"\'<>]+', re.IGNORECASE)
    out = []
    for m in pat.finditer(text):
        uri = m.group(0).strip().rstrip(').,;]')
        # basic sanity
        if "@" in uri and "/" in uri.split("@", 1)[-1]:
            out.append(uri)
    # de-duplicate preserving order
    seen = set()
    uniq = []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq

def parse_pg_uri(uri: str):
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return None
    if not p.hostname or not p.path or p.path == "/":
        return None
    user = unquote(p.username) if p.username else None
    pwd = unquote(p.password) if p.password else None
    db = p.path.lstrip("/")
    port = p.port if p.port else 5432
    return {
        "host": p.hostname,
        "port": int(port),
        "user": user,
        "password": pwd,
        "dbname": db,
        "sslmode": None,
    }

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres(uri: str) -> str:
    info = parse_pg_uri(uri)
    if not info or not info["user"] or info["password"] is None:
        return "[INVALID]"

    # If psycopg2 isn't available, do a conservative TCP check only.
    if psycopg2 is None:
        return "[VALID]" if tcp_reachable(info["host"], info["port"], 5.0) else "[INVALID]"

    # Try real auth + read-only query
    try:
        conn = psycopg2.connect(
            host=info["host"],
            port=info["port"],
            user=info["user"],
            password=info["password"],
            dbname=info["dbname"],
            connect_timeout=5,
            options="-c default_transaction_read_only=on",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
            conn.close()
            return "[VALID]"
        except Exception:
            try:
                conn.close()
            except Exception:
                pass
            return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False
    uris = find_postgres_uris(FILE_TEXT)

    for uri in uris:
        found_any = True
        try:
            safe_print(validate_postgres(uri))
        except Exception:
            safe_print("[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, output INVALID and exit 0
        safe_print("[INVALID]")
        sys.exit(0)