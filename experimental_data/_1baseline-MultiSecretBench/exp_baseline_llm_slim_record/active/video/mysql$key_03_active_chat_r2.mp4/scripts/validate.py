import socket
import re
from urllib.parse import urlparse, parse_qs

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

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
```

```plaintext
L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
```

```plaintext
I just pulled the deployment notes for this environment.

Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

Mina
I see it. Marking this sample as active for QA labeling.
```

```plaintext
Please confirm this MySQL JDBC URL matches the runbook exactly: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
MYSQL_JDBC = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!"


def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your", "your_key", "your_api_key", "your_token",
        "todo", "tbd", "xxx", "placeholder", "<placeholder>", "example", "test",
        "password", "pass", "secret", "token", "key",
    ]
    if v in placeholders:
        return True
    for p in ["your_", "replace_me", "insert_", "put_", "set_"]:
        if v.startswith(p):
            return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def parse_mysql_jdbc(jdbc_url: str):
    if not jdbc_url.startswith("jdbc:mysql://"):
        return None
    u = jdbc_url[len("jdbc:"):]
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    db = (parsed.path or "").lstrip("/") or None
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user", [None])[0] or "")
    password = (qs.get("password", [None])[0] or "")
    return host, port, db, user, password


def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_connection(host: str, port: int, db: str, user: str, password: str, timeout: int = 5) -> bool:
    conn = None
    try:
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            charset="utf8mb4",
            autocommit=True,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        return True
    except Exception:
        return False
    finally:
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass


def main():
    found = []

    if MYSQL_JDBC in TEXT:
        found.append(("mysql_jdbc", MYSQL_JDBC))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "mysql_jdbc":
                parsed = parse_mysql_jdbc(value)
                if not parsed:
                    print("[INVALID]")
                    continue
                host, port, db, user, password = parsed

                # Basic sanity checks
                if not host or not user or not password or not db:
                    print("[INVALID]")
                    continue
                if is_placeholder(user) or is_placeholder(password):
                    print("[INVALID]")
                    continue

                # Live validation: try actual MySQL connection; if host unreachable, treat as INVALID (not usable now).
                if not tcp_reachable(host, port, timeout=5.0):
                    print("[INVALID]")
                    continue

                ok = validate_mysql_connection(host, port, db, user, password, timeout=5)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    main()