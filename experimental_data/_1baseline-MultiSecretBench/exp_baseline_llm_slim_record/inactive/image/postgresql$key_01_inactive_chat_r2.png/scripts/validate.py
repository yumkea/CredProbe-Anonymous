import re
import socket
from urllib.parse import urlparse, unquote

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port:
            return False
        if u.username is None or u.password is None:
            return False
        user = unquote(u.username)
        pwd = unquote(u.password)
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return False
        # Live validation allowed: psycopg2 connect + SELECT 1
        try:
            import psycopg2  # type: ignore
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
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
            finally:
                conn.close()
            return True
        except Exception:
            # Treat auth/network failure as invalid
            return False
    except Exception:
        return False

def main():
    text = r"""以下是校正后的完整文字内容：

```
Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
```
"""
    found_validations = []

    # Detect PostgreSQL connection strings
    pg_candidates = re.findall(r'\bpostgresql://[^\s`"\']+', text)
    for uri in pg_candidates:
        found_validations.append(("postgresql_uri", uri))

    if not found_validations:
        print("[NOT_FOUND]")
        return

    for kind, value in found_validations:
        try:
            if kind == "postgresql_uri":
                ok = validate_postgres_conn_str(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit invalid for a conservative outcome
        print("[INVALID]")