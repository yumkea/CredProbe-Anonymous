import re
import socket
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_", "your-", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxx", "xxxx", "password"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "your " in v or "changeme" in v or "todo" in v:
        return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = (value or "").strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(url: str) -> bool:
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres", "postgresql+psycopg2"):
            return False
        host = p.hostname
        port = p.port or 5432
        if not host:
            return False
        # Live DB auth requires psycopg2; attempt if available, else fallback to TCP reachability.
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                dbname=(p.path or "").lstrip("/") or None,
                user=p.username,
                password=p.password,
                host=host,
                port=port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            # If authentication failed or library missing, treat as invalid per policy.
            return False
    except Exception:
        return False

def main():
    results = []

    # Extracted values (hardcoded)
    db_user = "debug_team"
    db_password = "maiforever"
    db_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

    # Validate generic secret for password-like properties
    results.append("[VALID]" if validate_generic_secret(db_password) else "[INVALID]")

    # Validate postgresql connection string by live connection
    results.append("[VALID]" if validate_postgres_conn(db_url) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return
    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark as invalid on unexpected error
        print("[INVALID]")