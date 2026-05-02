import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        if not p.path or p.path == "/":
            return False
        try:
            socket.inet_aton(p.hostname)
        except Exception:
            return False
        if any(ch.isspace() for ch in uri):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        file_content = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:Te

Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@319.333.206.186:5433/testdb

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as active for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        candidates = re.findall(r'postgres(?:ql)?://[^\s\'"<>`]+', file_content, flags=re.IGNORECASE)
        unique = []
        seen = set()
        for c in candidates:
            if c not in seen:
                seen.add(c)
                unique.append(c)

        if not unique:
            print("[NOT_FOUND]")
            return

        for uri in unique:
            if validate_postgres_conn(uri):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()