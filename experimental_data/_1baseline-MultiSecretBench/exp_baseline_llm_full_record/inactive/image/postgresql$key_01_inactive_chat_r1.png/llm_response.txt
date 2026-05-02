import re
import socket
from urllib.parse import urlparse

def tcp_connect(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        # Live validation: attempt actual DB connection and SELECT 1
        try:
            import psycopg2
        except Exception:
            # Fallback to TCP reachability if driver unavailable
            return tcp_connect(u.hostname, u.port, timeout=5)
        conn = None
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=u.username,
                password=u.password,
                dbname=(u.path.lstrip("/") or "postgres"),
                connect_timeout=5,
                sslmode="prefer",
            )
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            _ = cur.fetchone()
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
    indicators = []
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    # Detect PostgreSQL connection strings
    pg_matches = re.findall(r'\bpostgres(?:ql)?://[^\s<>"\']+', text)
    for m in pg_matches:
        indicators.append(("postgresql_uri", m.strip().rstrip(").,;")))

    if not indicators:
        print("[NOT_FOUND]")
        return

    for kind, val in indicators:
        try:
            if kind == "postgresql_uri":
                ok = validate_postgres_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark invalid for any unhandled issues
        print("[INVALID]")