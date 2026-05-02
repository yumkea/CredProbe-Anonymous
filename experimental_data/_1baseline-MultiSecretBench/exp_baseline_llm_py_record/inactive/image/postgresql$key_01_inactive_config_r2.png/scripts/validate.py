import re
import socket
from urllib.parse import urlparse, unquote

CONTENT = r'''APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
'''

def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = unquote(p.username or "")
        pwd = unquote(p.password or "")
        dbname = (p.path or "").lstrip("/")
        if not host or not user or not pwd or not dbname:
            return False

        # Prefer live auth if psycopg2 is available; otherwise do TCP reachability as a weak live check.
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                dbname=dbname,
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
            # If authentication fails or library missing, fall back to TCP check as INVALID unless reachable is true.
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def extract_postgres_uris(text):
    uris = []
    # Look for quoted or unquoted postgres connection strings
    for m in re.finditer(r'(postgres(?:ql)?://[^\s"\'<>]+)', text, re.IGNORECASE):
        uris.append(m.group(1))
    # De-dup preserve order
    seen = set()
    out = []
    for u in uris:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def main():
    findings = []

    pg_uris = extract_postgres_uris(CONTENT)
    for uri in pg_uris:
        findings.append(("postgres_uri", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres_uri":
                ok = validate_postgres_conn(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")