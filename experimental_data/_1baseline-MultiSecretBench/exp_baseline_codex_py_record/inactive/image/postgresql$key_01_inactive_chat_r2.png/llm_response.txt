import re
from urllib.parse import urlparse

def validate_postgres_conn(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or len(p.path) <= 1:
            return False
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it."""
        findings = re.findall(r'postgres(?:ql)?://[^\s\'"`]+', content, flags=re.IGNORECASE)
        if not findings:
            print("[NOT_FOUND]")
            return
        for item in findings:
            if validate_postgres_conn(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()