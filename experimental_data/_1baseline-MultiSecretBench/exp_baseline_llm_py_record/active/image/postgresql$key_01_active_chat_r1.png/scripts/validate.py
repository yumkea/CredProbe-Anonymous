import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_uri(uri: str, timeout: float = 5.0) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.path or p.path == "/":
            return False
        user = unquote(p.username or "")
        pwd = unquote(p.password or "")
        dbname = p.path.lstrip("/")
        if not user or not pwd or not dbname:
            return False

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((p.hostname, int(p.port)))
        finally:
            try:
                s.close()
            except Exception:
                pass
        return True
    except Exception:
        return False

def find_secrets(text: str):
    found = []
    # PostgreSQL connection string
    for m in re.finditer(r'\bpostgresql://[^\s<>"\']+', text):
        found.append(("postgresql_uri", m.group(0)))
    return found

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the Database Connection String here so we can verify the integration: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
        secrets = find_secrets(content)
        if not secrets:
            print("[NOT_FOUND]")
            return

        for kind, val in secrets:
            if kind == "postgresql_uri":
                ok = validate_postgres_uri(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()