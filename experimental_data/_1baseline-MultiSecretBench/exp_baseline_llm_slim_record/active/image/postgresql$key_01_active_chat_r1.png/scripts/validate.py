import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_tcp(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        if not host or not (1 <= int(port) <= 65535):
            return False
        # Live validation per constraints: TCP reachability for SQLServer/Oracle/Cassandra,
        # but PostgreSQL requires psycopg2. We'll attempt psycopg2; if not possible, fall back to TCP.
        try:
            import psycopg2  # type: ignore
            dbname = (u.path or "").lstrip("/") or "postgres"
            user = unquote(u.username or "")
            password = unquote(u.password or "")
            conn = psycopg2.connect(
                host=host,
                port=int(port),
                user=user,
                password=password,
                dbname=dbname,
                connect_timeout=int(max(1, timeout)),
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
            # Fallback: if TCP reachable but auth can't be tested, count as INVALID (cannot verify usable).
            try:
                with socket.create_connection((host, int(port)), timeout=timeout):
                    return False
            except Exception:
                return False
    except Exception:
        return False

def find_postgres_urls(text: str):
    # Conservative match to reduce false positives; stop at whitespace.
    pattern = re.compile(r'\bpostgresql://[^\s<>"\']+|\bpostgres://[^\s<>"\']+')
    return pattern.findall(text)

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = []

        pg_urls = find_postgres_urls(content)
        for u in pg_urls:
            found.append(("postgresql_url", u))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            ok = False
            try:
                if typ == "postgresql_url":
                    ok = validate_postgres_tcp(val, timeout=5.0)
                else:
                    ok = False
            except Exception:
                ok = False
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; no [ERROR] output.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()