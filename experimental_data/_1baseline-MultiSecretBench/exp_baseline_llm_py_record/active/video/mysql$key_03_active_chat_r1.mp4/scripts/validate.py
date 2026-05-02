import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(jdbc_url):
    # Supports: jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        host = u.hostname
        port = u.port or 3306
        if not host:
            return False
        # Live validation: TCP reachability to MySQL port
        return tcp_check(host, port, timeout=5)
    except Exception:
        return False

def extract_mysql_jdbc_urls(text):
    # conservative: only valid "jdbc:mysql://..."
    pat = re.compile(r'\bjdbc:mysql://[^\s<>"\'\)\]]+', re.IGNORECASE)
    urls = []
    for m in pat.finditer(text):
        s = m.group(0).rstrip('.,;')
        urls.append(s)
    # de-dup preserve order
    seen = set()
    out = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out

def has_credentials_in_jdbc(jdbc_url):
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        u = urlparse(jdbc_url[len("jdbc:"):])
        q = parse_qs(u.query)
        user = q.get("user", [""])[0]
        pwd = q.get("password", [""])[0]
        return bool(user) and bool(pwd)
    except Exception:
        return False

def main():
    try:
        file_text = """Mina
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
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass123!
```

```
Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
```

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

```plaintext
I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.
```

I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
I see it. Marking this sample as active for QA labeling.

```markdown
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```

```plaintext
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
```"""
        urls = extract_mysql_jdbc_urls(file_text)

        # Filter to secrets-bearing items: JDBC URLs with credentials; otherwise treat as DB endpoint (still sensitive)
        findings = []
        for u in urls:
            # include any jdbc mysql url as database connectivity target
            findings.append(u)

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for u in findings:
            ok = validate_mysql_jdbc(u)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()