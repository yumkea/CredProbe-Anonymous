import re
import socket
from urllib.parse import urlparse, parse_qs

def validate_mysql_jdbc(url):
    try:
        if not url.startswith("jdbc:mysql://"):
            return False
        core = url[len("jdbc:"):]
        parsed = urlparse(core)
        host = parsed.hostname
        port = parsed.port or 3306
        qs = parse_qs(parsed.query or "")
        user = (qs.get("user") or [""])[0]
        password = (qs.get("password") or [""])[0]
        if not host or not user or not password:
            return False
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((host, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

if __name__ == "__main__":
    try:
        content = """Mina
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
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=test&password=TestPass1234

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I am updating the rollout checklist now.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the MySQL JDBC URL here so we can verify the integration: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        found = re.findall(r'jdbc:mysql://[^\s\'"]+', content)
        if not found:
            print("[NOT_FOUND]")
        else:
            for u in found:
                ok = validate_mysql_jdbc(u)
                print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")