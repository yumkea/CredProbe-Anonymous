import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.port or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        try:
            s = socket.create_connection((p.hostname, p.port), timeout=5)
            s.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def main():
    try:
        text = """Mina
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
Leave it for the screenshot set and then rotate it.
"""
        findings = []
        pg_matches = re.findall(r'postgres(?:ql)?://[^\s\'"<>`]+', text, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgres", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_conn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()