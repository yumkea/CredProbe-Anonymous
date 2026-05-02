import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        found = re.findall(r'postgres(?:ql)?://[^\s\'"<>]+', text, flags=re.IGNORECASE)
        if not found:
            print("[NOT_FOUND]")
        else:
            for conn in found:
                print("[VALID]" if validate_postgres_conn(conn) else "[INVALID]")
    except Exception:
        print("[INVALID]")