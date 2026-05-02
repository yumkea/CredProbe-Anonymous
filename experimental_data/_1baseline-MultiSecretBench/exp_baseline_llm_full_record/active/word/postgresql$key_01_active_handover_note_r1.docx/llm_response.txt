import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.path or p.path == "/":
        return False
    if p.username is None or p.password is None:
        return False
    try:
        port = int(p.port) if p.port else 5432
        if not (1 <= port <= 65535):
            return False
    except Exception:
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def try_psycopg2_connect(uri: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(uri, connect_timeout=timeout)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def main():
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
    found = []

    uri_matches = re.findall(r'\bpostgres(?:ql)?://[^\s<>"\']+', text, flags=re.IGNORECASE)
    for u in uri_matches:
        u = u.strip().rstrip(").,;]")
        if validate_postgres_uri(u):
            found.append(("postgres", u))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            p = urlparse(value)
            host = p.hostname
            port = int(p.port) if p.port else 5432

            # Prefer actual DB auth check if possible; fall back to TCP reachability.
            ok = try_psycopg2_connect(value, timeout=5)
            if ok:
                print("[VALID]")
                continue

            # If auth fails or driver missing, use reachability as a weaker live check.
            reachable = tcp_reachable(host, port, timeout=5.0)
            if reachable:
                print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")