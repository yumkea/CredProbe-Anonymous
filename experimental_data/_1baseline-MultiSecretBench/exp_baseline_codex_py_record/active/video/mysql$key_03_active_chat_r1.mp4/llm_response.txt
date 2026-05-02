import re
import socket
from urllib.parse import urlparse, parse_qs

def check_tcp(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url):
    try:
        m = re.match(r'^jdbc:mysql://([^:/?#]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$', url.strip(), re.IGNORECASE)
        if not m:
            return False
        host = m.group(1)
        port = int(m.group(2) or 3306)
        query = m.group(4) or ""
        params = parse_qs(query, keep_blank_values=True)
        user = (params.get("user", [""])[0] or "").strip()
        password = (params.get("password", [""])[0] or "").strip()
        if not user or not password:
            return False
        if len(password) < 8:
            return False
        return check_tcp(host, port, timeout=5)
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = r"""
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
        found = re.findall(r'jdbc:mysql://[^\s\'"]+', text, flags=re.IGNORECASE)
        unique = []
        seen = set()
        for u in found:
            if u not in seen:
                seen.add(u)
                unique.append(u)

        results = 0
        for u in unique:
            results += 1
            if validate_mysql_jdbc(u):
                print("[VALID]")
            else:
                print("[INVALID]")

        if results == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")