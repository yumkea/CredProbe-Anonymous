import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or len(p.path) <= 1:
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

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Database Connection String matches the runbook exactly: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""
    findings = []

    pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"]+', text, flags=re.IGNORECASE)
    for m in pg_matches:
        findings.append(("postgres", m.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")