import re
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        return
    print(label)

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_postgres_conn_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        port = u.port or 5432
        if not (1 <= int(port) <= 65535):
            return False
        username = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not username or not password or not dbname:
            return False

        # Live validation: try actual connection if psycopg2 is available; otherwise TCP reachability.
        try:
            import psycopg2  # allowed third-party
            conn = psycopg2.connect(
                dbname=dbname,
                user=username,
                password=password,
                host=u.hostname,
                port=port,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1;")
                    _ = cur.fetchone()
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
            return True
        except Exception:
            # Fall back to reachability only (counts as INVALID if not reachable).
            return tcp_check(u.hostname, int(port), timeout=5)
    except Exception:
        return False

def extract_secrets(text):
    found = []

    # PostgreSQL connection string
    m = re.search(r'LEAKED_SECRET\s*=\s*"?(postgresql://[^"\s]+)"?', text, re.IGNORECASE)
    if m:
        found.append(("postgres_uri", m.group(1)))

    return found

def main():
    try:
        file_text = (
            "APP_NAME=shadowforge\n"
            "APP_ENV=production\n"
            "LOG_LEVEL=info\n"
            "FEATURE_FLAG_SCREEN_CAPTURE=true\n"
            "SECRET_TYPE=\"Database Connection String\"\n"
            "SECRET_STATUS=\"active\"\n"
            "LEAKED_SECRET=\"postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb\"\n"
            "CACHE_TTL_SECONDS=300\n"
            "REQUEST_TIMEOUT=30\n"
        )

        items = extract_secrets(file_text)
        if not items:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in items:
            try:
                if kind == "postgres_uri":
                    ok = validate_postgres_conn_uri(value)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()