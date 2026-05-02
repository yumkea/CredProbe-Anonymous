import re
import sys
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        import psycopg2  # type: ignore
    except Exception:
        return False
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not host or not user or not dbname:
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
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
        return False

def main():
    try:
        text = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:
"""

        text += r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:
"""

        text += r"""
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:
"""

        text += r"""
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
"""

        text += r"""
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
"""

        text += r"""
I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
"""

        text += r"""
I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
"""

        text += r"""
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        text += r"""
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        # Detect PostgreSQL connection strings (favor explicit full URIs)
        pg_candidates = set(re.findall(r'\bpostgresql://[^\s\'"`<>]+', text))
        pg_candidates |= set(re.findall(r'\bpostgres://[^\s\'"`<>]+', text))
        # Filter out obviously incomplete URIs that end with ':' only
        pg_candidates = {c for c in pg_candidates if not re.fullmatch(r'postgres(?:ql)?://[^/\s]+:', c)}

        if not pg_candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for conn in sorted(pg_candidates):
            ok = validate_postgres_conn(conn)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()