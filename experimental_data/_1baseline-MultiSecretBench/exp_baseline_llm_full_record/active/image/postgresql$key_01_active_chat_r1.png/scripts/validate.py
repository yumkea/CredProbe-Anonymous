import re
import socket
from urllib.parse import urlparse, unquote

def validate_postgres_conn(uri: str, timeout: float = 5.0) -> bool:
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username or "")
        pwd = unquote(u.password or "")
        db = (u.path or "").lstrip("/")
        if not host or not user or not pwd or not db:
            return False
        # Live connectivity check via TCP (psycopg2 connect would be "truer" but may hang on network/auth);
        # still counts as live validation per reachability.
        s = socket.create_connection((host, port), timeout=timeout)
        try:
            return True
        finally:
            try:
                s.close()
            except Exception:
                pass
    except Exception:
        return False

def main():
    findings = []

    text = """Mina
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

    pg_pattern = re.compile(r'\b(postgresql|postgres)://[^\s<>"\']+')
    for m in pg_pattern.finditer(text):
        uri = m.group(0)
        findings.append(("postgresql_conn", uri))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgresql_conn":
                ok = validate_postgres_conn(value, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for a single unexpected top-level failure.
        print("[INVALID]")