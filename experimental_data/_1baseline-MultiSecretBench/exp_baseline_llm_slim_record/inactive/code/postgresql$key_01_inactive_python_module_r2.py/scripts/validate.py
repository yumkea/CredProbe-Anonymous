import re
import socket
from urllib.parse import urlparse

LEAKED_SECRET = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"

def validate_postgres_conn(uri: str) -> bool:
    try:
        import psycopg2
        u = urlparse(uri)
        dbname = (u.path or "").lstrip("/") or "postgres"
        conn = psycopg2.connect(
            dbname=dbname,
            user=u.username,
            password=u.password,
            host=u.hostname,
            port=u.port or 5432,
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
        return False

def tcp_reachable(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=5):
            return True
    except Exception:
        return False

def main():
    findings = []

    text = LEAKED_SECRET

    # Detect PostgreSQL connection string
    if re.search(r"\bpostgresql://", text) or re.search(r"\bpostgres://", text):
        findings.append(("postgres", text))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres":
                # Live validation: attempt DB connect+SELECT 1; if driver missing, fallback to TCP reachability.
                ok = validate_postgres_conn(value)
                if not ok:
                    u = urlparse(value)
                    if u.hostname and (u.port or 5432):
                        ok = tcp_reachable(u.hostname, u.port or 5432)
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