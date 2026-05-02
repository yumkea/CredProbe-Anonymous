import re
import socket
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

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|test|example|sample|changeme|change_me|your[_-]?(?:key|token|password|secret)|todo|null|none|placeholder)$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if "<" in v and ">" in v:
        return True
    return False

def parse_mysql_jdbc(url: str):
    s = url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return None
    # Convert to parseable URL
    u = s[len("jdbc:"):]
    parsed = urlparse(u)
    host = parsed.hostname
    port = parsed.port or 3306
    db = parsed.path.lstrip("/") if parsed.path else ""
    qs = parse_qs(parsed.query or "")
    user = (qs.get("user") or qs.get("username") or [""])[0]
    password = (qs.get("password") or qs.get("passwd") or [""])[0]
    return host, port, db, user, password

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url: str) -> str:
    try:
        parsed = parse_mysql_jdbc(url)
        if not parsed:
            return "[INVALID]"
        host, port, db, user, password = parsed
        if not host or not user or password is None:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(password):
            return "[INVALID]"
        # Live validation: attempt actual MySQL connect and SELECT 1
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return "[VALID]"
    except Exception:
        # If TCP isn't reachable, still treat as INVALID (no successful live validation)
        return "[INVALID]"

def find_mysql_jdbc_urls(text: str):
    # Restrict to explicit jdbc:mysql URLs
    pat = re.compile(r"\bjdbc:mysql://[^\s'\"<>]+", re.IGNORECASE)
    found = []
    for m in pat.finditer(text):
        u = m.group(0).rstrip(").,;")
        found.append(u)
    # de-dup preserving order
    seen = set()
    uniq = []
    for u in found:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq

def main():
    try:
        urls = find_mysql_jdbc_urls(TEXT)
        if not urls:
            print("[NOT_FOUND]")
            return
        for u in urls:
            print(validate_mysql_jdbc(u))
    except Exception:
        # Must not raise; also must not print [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()