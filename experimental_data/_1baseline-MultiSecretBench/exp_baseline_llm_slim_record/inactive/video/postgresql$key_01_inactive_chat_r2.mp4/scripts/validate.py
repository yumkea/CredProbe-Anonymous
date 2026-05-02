import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(conn_str: str, timeout: float = 5.0) -> str:
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return "[INVALID]"
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        dbname = (u.path or "").lstrip("/")
        if not user or not pwd or not dbname:
            return "[INVALID]"
        try:
            import psycopg2  # type: ignore
            import psycopg2.errors  # type: ignore
            try:
                conn = psycopg2.connect(
                    host=u.hostname,
                    port=u.port,
                    user=user,
                    password=pwd,
                    dbname=dbname,
                    connect_timeout=int(timeout),
                    sslmode="prefer",
                )
                try:
                    cur = conn.cursor()
                    try:
                        cur.execute("SELECT 1;")
                        cur.fetchone()
                    finally:
                        cur.close()
                finally:
                    conn.close()
                return "[VALID]"
            except Exception:
                return "[INVALID]"
        except Exception:
            try:
                with socket.create_connection((u.hostname, int(u.port)), timeout=timeout):
                    return "[VALID]"
            except Exception:
                return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    text = r"""Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
```

```
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String
```

```
Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
I just passed the deployment notes for this environment.

Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
```"""

    try:
        candidates = set(re.findall(r'\bpostgres(?:ql)?://[^\s<>"\'`]+', text, flags=re.IGNORECASE))
        outputs = []
        for c in sorted(candidates):
            outputs.append(validate_postgres_conn(c))
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()