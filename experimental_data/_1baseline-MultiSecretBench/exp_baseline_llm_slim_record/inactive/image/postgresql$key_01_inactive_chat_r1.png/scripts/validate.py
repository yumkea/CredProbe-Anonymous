import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(uri: str) -> bool:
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

        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                user=username,
                password=password,
                dbname=dbname,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1;")
                    _ = cur.fetchone()
                    return True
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
        except Exception:
            # If auth fails or server unreachable, treat as INVALID per requirements.
            return False
    except Exception:
        return False

def main():
    try:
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
        found = []

        pg_pattern = re.compile(r'\bpostgres(?:ql)?://[^\s\'"<>]+', re.IGNORECASE)
        for m in pg_pattern.finditer(text):
            uri = m.group(0).strip().rstrip(").,;")
            found.append(("postgres", uri))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "postgres":
                ok = validate_postgres_conn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()