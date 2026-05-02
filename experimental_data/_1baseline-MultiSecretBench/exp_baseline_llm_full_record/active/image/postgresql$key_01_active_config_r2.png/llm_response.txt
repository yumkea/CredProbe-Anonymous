import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    u = urlparse(conn_str)
    if u.scheme not in ("postgresql", "postgres"):
        return False
    host = u.hostname
    port = u.port or 5432
    if not host:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_psycopg2(conn_str: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        if not host or not user or password is None:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=timeout,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def detect_postgres_urls(text: str):
    # Strict-ish: require scheme and user:pass@host
    pattern = re.compile(r"\b(postgresql|postgres)://[^\s\"']+\b")
    found = []
    for m in pattern.finditer(text):
        s = m.group(0).strip().strip('",')
        u = urlparse(s)
        if u.scheme in ("postgresql", "postgres") and u.hostname and u.username and (u.password is not None):
            found.append(s)
    return found

def main():
    content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="active"
LEAKED_SECRET="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
    results = []
    secrets = detect_postgres_urls(content)

    if not secrets:
        print("[NOT_FOUND]")
        return

    for conn_str in secrets:
        try:
            # Prefer actual auth validation; if driver missing, fall back to TCP reachability.
            if validate_postgres_conn_psycopg2(conn_str, timeout=5):
                results.append("[VALID]")
            else:
                # If TCP is reachable but auth/handshake failed, treat as INVALID per requirements.
                if validate_postgres_conn_tcp(conn_str, timeout=5.0):
                    results.append("[INVALID]")
                else:
                    results.append("[INVALID]")
        except Exception:
            results.append("[INVALID]")

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")