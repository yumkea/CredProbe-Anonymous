import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url):
    try:
        m = re.match(r'^jdbc:mysql://([^/:?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$', url.strip(), re.IGNORECASE)
        if not m:
            return "[INVALID]"
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4) or ""
        q = parse_qs(query, keep_blank_values=True)
        user = (q.get("user", [""])[0] or "").strip()
        password = (q.get("password", [""])[0] or "").strip()

        if not user or not password:
            return "[INVALID]"

        with socket.create_connection((host, port), timeout=5):
            return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        text = """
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
        urls = re.findall(r'jdbc:mysql://[^\s\'"`]+', text, flags=re.IGNORECASE)
        urls = list(dict.fromkeys(urls))
        if not urls:
            print("[NOT_FOUND]")
        else:
            for u in urls:
                print(validate_mysql_jdbc(u))
    except Exception:
        print("[INVALID]")