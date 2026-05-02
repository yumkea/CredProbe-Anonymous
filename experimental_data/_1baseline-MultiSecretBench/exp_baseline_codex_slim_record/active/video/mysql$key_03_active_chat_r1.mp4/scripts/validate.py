import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(jdbc_url):
    try:
        m = re.match(r"^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", jdbc_url.strip(), re.IGNORECASE)
        if not m:
            return "[INVALID]"
        host = m.group(1)
        port = int(m.group(2) or "3306")
        query = m.group(4) or ""
        params = parse_qs(query, keep_blank_values=True)
        user = (params.get("user") or [""])[0]
        password = (params.get("password") or [""])[0]

        # Require credentials for this finding to be considered a secret credential
        if not user or not password:
            return "[INVALID]"

        # Placeholder check
        placeholders = {"xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test", "password"}
        if user.strip().lower() in placeholders or password.strip().lower() in placeholders:
            return "[INVALID]"

        # Live connectivity check (as required fallback when DB library for JDBC string isn't used)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
        finally:
            s.close()
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        content = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: idbc:mysql://219.223.206.186:3307/testd

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testd

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass123!

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Mina
I see it. Marking this sample as active for QA labeling.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        urls = re.findall(r"jdbc:mysql://[^\s`\"']+", content, flags=re.IGNORECASE)
        unique_urls = []
        seen = set()
        for u in urls:
            if u not in seen:
                seen.add(u)
                unique_urls.append(u)

        found = False
        for u in unique_urls:
            if "user=" in u and "password=" in u:
                found = True
                print(validate_mysql_jdbc(u))

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")