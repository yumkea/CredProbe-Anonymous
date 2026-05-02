import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(conn_str, timeout=5):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or p.password is None or not p.hostname or not p.path or p.path == "/":
            return False
        port = p.port or 5432
        s = socket.create_connection((p.hostname, port), timeout=timeout)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:

Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:

Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:

Leo

I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

I am updating the rollout checklist now.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.

Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""
        pattern = r'postgres(?:ql)?://[^\s\'"`]+'
        found = sorted(set(re.findall(pattern, text)))
        if not found:
            print("[NOT_FOUND]")
            return

        for conn in found:
            ok = validate_postgres_conn(conn)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()