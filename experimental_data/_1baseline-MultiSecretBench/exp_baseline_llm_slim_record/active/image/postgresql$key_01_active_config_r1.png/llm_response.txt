import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname:
            return False
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        db = (u.path or "").lstrip("/")
        if not user or not pwd or not db:
            return False

        try:
            import psycopg2
        except Exception:
            # Fallback: only TCP reachability check if driver unavailable
            s = socket.create_connection((u.hostname, port), timeout=5)
            s.close()
            return True

        conn = psycopg2.connect(
            host=u.hostname,
            port=port,
            user=user,
            password=pwd,
            dbname=db,
            connect_timeout=5,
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

def main():
    found = 0
    results = []

    leaked = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    if re.match(r"^postgres(ql)?://", leaked.strip(), re.IGNORECASE):
        found += 1
        ok = validate_postgres_conn_str(leaked.strip())
        results.append("[VALID]" if ok else "[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if any, else not found.
        print("[INVALID]")