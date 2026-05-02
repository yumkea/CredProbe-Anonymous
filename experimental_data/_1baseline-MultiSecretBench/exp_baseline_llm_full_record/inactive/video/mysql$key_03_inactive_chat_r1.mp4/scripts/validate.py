import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

TEXT = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd
```

```
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd
```

```text
Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testd
```

```plaintext
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass1234
```

```
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

```plaintext
I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.
```

```markdown
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
```
"""

def tcp_check(host, port, timeout=5.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc_url(url):
    try:
        if not url.lower().startswith("jdbc:mysql://"):
            return False
        u = urlparse(url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        if not host:
            return False
        qs = parse_qs(u.query or "", keep_blank_values=True)
        user = (qs.get("user", [""])[0] or "").strip()
        pwd = (qs.get("password", [""])[0] or "").strip()
        # If credentials are present, do live auth; otherwise just check connectivity.
        if user or pwd:
            try:
                import pymysql
                conn = pymysql.connect(
                    host=host,
                    port=port,
                    user=unquote(user),
                    password=unquote(pwd),
                    database=(u.path or "/").lstrip("/") or None,
                    connect_timeout=5,
                    read_timeout=5,
                    write_timeout=5,
                    autocommit=True,
                    charset="utf8mb4",
                )
                try:
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1")
                        cur.fetchone()
                    return True
                finally:
                    try:
                        conn.close()
                    except Exception:
                        pass
            except Exception:
                return False
        else:
            return tcp_check(host, port, timeout=5.0)
    except Exception:
        return False

def main():
    try:
        found = []
        # Capture jdbc:mysql://... up to whitespace or closing punctuation
        for m in re.finditer(r'jdbc:mysql://[^\s\'"<>`]+', TEXT, flags=re.IGNORECASE):
            found.append(m.group(0).rstrip(").,;]}>"))

        # Also detect "idbc:mysql://" typo but do not treat as valid secret/conn string per targets; ignore.
        # Deduplicate
        seen = set()
        urls = []
        for u in found:
            if u not in seen:
                seen.add(u)
                urls.append(u)

        if not urls:
            print("[NOT_FOUND]")
            return

        for u in urls:
            ok = validate_mysql_jdbc_url(u)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; choose conservative invalid if something was detected, else not_found.
        try:
            # If we got here, likely detection failed; output NOT_FOUND to avoid false positives.
            print("[NOT_FOUND]")
        except Exception:
            pass

if __name__ == "__main__":
    main()