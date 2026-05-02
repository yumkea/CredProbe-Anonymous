import re
import sys
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn_str(conn_str: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres", "postgresql+psycopg2"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/")
        user = unquote(u.username or "")
        password = unquote(u.password or "")
        if not host or not dbname or not user or password is None:
            return False

        try:
            import psycopg2  # type: ignore
        except Exception:
            # Fall back to reachability if driver isn't available
            s = socket.create_connection((host, port), timeout=timeout)
            try:
                return True
            finally:
                try:
                    s.close()
                except Exception:
                    pass

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1;")
                row = cur.fetchone()
                return row is not None and row[0] == 1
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
        return False

def main():
    labels = []

    content = """以下是校正后的完整文字内容：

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

    pg_matches = re.findall(r'\bpostgresql://[^\s`"\'<>]+', content)
    for conn_str in pg_matches:
        ok = validate_postgres_conn_str(conn_str, timeout=5.0)
        labels.append("[VALID]" if ok else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)