import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
```

```plaintext
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.
Please confirm this MySQL IDBC URL matches the
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL IDBC URL matches the
```

```
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the
```

```plaintext
Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the
```

```
Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

Mina
I see it. Marking this sample as inactive for QA labeling.
```

```plaintext
Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
TIMEOUT = 5


def extract_mysql_jdbc_urls(text):
    # jdbc:mysql://host:port/db?user=...&password=...
    pat = re.compile(r'jdbc:mysql://[^\s<>"\'`]+', re.IGNORECASE)
    urls = []
    for m in pat.finditer(text):
        u = m.group(0).rstrip(").,;]}")
        urls.append(u)
    # de-dup preserving order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            out.append(u)
            seen.add(u)
    return out


def parse_mysql_jdbc(url):
    # Strip jdbc:
    if not url.lower().startswith("jdbc:mysql://"):
        return None
    raw = "mysql://" + url[len("jdbc:"):]
    p = urlparse(raw)
    host = p.hostname
    port = p.port or 3306
    db = (p.path or "").lstrip("/") or None
    qs = parse_qs(p.query or "", keep_blank_values=True)
    user = qs.get("user", [None])[0]
    password = qs.get("password", [None])[0]
    if user is not None:
        user = unquote(user)
    if password is not None:
        password = unquote(password)
    return host, port, db, user, password


def tcp_reachable(host, port, timeout=TIMEOUT):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc(url):
    try:
        parsed = parse_mysql_jdbc(url)
        if not parsed:
            return False
        host, port, db, user, password = parsed
        if not host or not user or password is None or not db:
            return False

        # Ensure port reachable quickly before auth attempt
        if not tcp_reachable(host, port, timeout=TIMEOUT):
            return False

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=db,
                connect_timeout=TIMEOUT,
                read_timeout=TIMEOUT,
                write_timeout=TIMEOUT,
                autocommit=True,
                charset="utf8mb4",
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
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
    try:
        urls = extract_mysql_jdbc_urls(TEXT)
        if not urls:
            print("[NOT_FOUND]")
            return

        for u in urls:
            ok = validate_mysql_jdbc(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if any, otherwise not_found.
        try:
            urls = extract_mysql_jdbc_urls(TEXT)
            if not urls:
                print("[NOT_FOUND]")
            else:
                for _ in urls:
                    print("[INVALID]")
        except Exception:
            print("[NOT_FOUND]")


if __name__ == "__main__":
    main()