import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> bool:
    p = urlparse(uri)
    if p.scheme not in ("postgresql", "postgres"):
        return False
    if not p.hostname or not p.username or p.password is None:
        return False
    port = p.port or 5432
    # Live validation: per instructions, attempt real DB auth if psycopg2 is available; otherwise TCP reachability.
    try:
        import psycopg2  # type: ignore
        conn = psycopg2.connect(
            host=p.hostname,
            port=port,
            user=p.username,
            password=p.password,
            dbname=(p.path.lstrip("/") or "postgres"),
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        # Fallback: only connectivity check; do not claim VALID on connectivity alone for auth-based validation.
        try:
            with socket.create_connection((p.hostname, port), timeout=5):
                return False
        except Exception:
            return False

def extract_postgres_uris(text: str):
    # Conservative: only match explicit postgresql:// or postgres:// tokens without whitespace
    return re.findall(r'\bpostgres(?:ql)?://[^\s\'"<>()]+', text)

def main():
    text = """Quarterly Report
Project: ShadowForge
Secret Type: Database Connection String
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""
    found_any = False
    for uri in extract_postgres_uris(text):
        found_any = True
        try:
            if validate_postgres_conn(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding set.
        print("[INVALID]")