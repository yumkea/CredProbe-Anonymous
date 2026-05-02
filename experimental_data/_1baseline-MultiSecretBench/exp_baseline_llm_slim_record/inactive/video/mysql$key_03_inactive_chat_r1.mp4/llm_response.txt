import re
import socket
from urllib.parse import urlparse, parse_qs

TIMEOUT = 5.0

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

def tcp_reachable(host: str, port: int, timeout: float = TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url: str) -> bool:
    u = url.strip()
    if not u.lower().startswith("jdbc:mysql://"):
        return False
    # Strip jdbc: prefix for parsing
    try:
        parsed = urlparse(u[5:])  # remove "jdbc:"
        host = parsed.hostname
        port = parsed.port or 3306
        if not host or port <= 0 or port > 65535:
            return False
        # Live validation per constraints: TCP connectivity check
        return tcp_reachable(host, port, TIMEOUT)
    except Exception:
        return False

def extract_mysql_jdbc_urls(text: str):
    # capture jdbc:mysql://... until whitespace or quote/backtick
    pattern = re.compile(r'\bjdbc:mysql://[^\s`"\']+', re.IGNORECASE)
    return list(dict.fromkeys(m.group(0) for m in pattern.finditer(text)))

def main():
    results_printed = 0
    urls = extract_mysql_jdbc_urls(TEXT)

    # Only validate actual JDBC MySQL URLs (exclude typos like idbc:mysql)
    for url in urls:
        try:
            ok = validate_mysql_jdbc(url)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")
        results_printed += 1

    if results_printed == 0:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID for a single unknown failure path
        print("[INVALID]")