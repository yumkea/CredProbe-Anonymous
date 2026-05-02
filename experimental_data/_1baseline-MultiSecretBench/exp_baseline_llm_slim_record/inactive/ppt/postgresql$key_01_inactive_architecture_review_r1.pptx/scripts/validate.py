import re
import sys
import socket
from urllib.parse import urlparse

try:
    import psycopg2
except Exception:
    psycopg2 = None

FILE_TEXT = """Architecture Review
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

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def extract_postgres_urls(text: str):
    # Conservative: stop at whitespace or quotes
    pattern = re.compile(r'\bpostgresql://[^\s"\'<>]+|\bpostgres://[^\s"\'<>]+')
    urls = []
    for m in pattern.finditer(text):
        u = m.group(0).strip().rstrip(".,);")
        if u not in urls:
            urls.append(u)
    return urls

def tcp_check(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.path:
            return False
        dbname = p.path.lstrip("/")
        if not dbname:
            return False

        # If psycopg2 unavailable, fall back to TCP reachability as best-effort.
        if psycopg2 is None:
            return tcp_check(p.hostname, int(p.port), timeout=5.0)

        conn = None
        try:
            conn = psycopg2.connect(
                dbname=dbname,
                user=p.username or "",
                password=p.password or "",
                host=p.hostname,
                port=int(p.port),
                connect_timeout=5,
                sslmode="prefer",
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    found_any = False

    pg_urls = extract_postgres_urls(FILE_TEXT)
    for url in pg_urls:
        found_any = True
        ok = validate_postgres_conn(url)
        safe_print("[VALID]" if ok else "[INVALID]")

    if not found_any:
        safe_print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid rather than raising.
        safe_print("[INVALID]")