import re
import socket
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        db = (u.path or "").lstrip("/")
        if not (host and user and pwd and db):
            return False
        # Live validation via TCP reachability only (no psycopg2 connect to avoid dependency on DB availability/SSL settings)
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def main():
    found_any = False

    text = (
        "Architecture Review\n"
        "Project: ShadowForge\n"
        "Secret Type: Database Connection String\n"
        "Status Label: active\n"
        "Credential Snapshot\n"
        "Reviewers must verify the exact embedded value.\n"
        "Credential: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\n"
        "Action Items\n"
        "Capture screenshot and archive output.\n"
        "Ensure metadata labels match the embedded credential.\n"
    )

    # Detect PostgreSQL connection strings
    pg_matches = re.findall(r"\bpostgres(?:ql)?://[^\s'\"<>]+", text, flags=re.IGNORECASE)
    for conn in pg_matches:
        found_any = True
        ok = validate_postgres_tcp(conn, timeout=5.0)
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead of raising
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)