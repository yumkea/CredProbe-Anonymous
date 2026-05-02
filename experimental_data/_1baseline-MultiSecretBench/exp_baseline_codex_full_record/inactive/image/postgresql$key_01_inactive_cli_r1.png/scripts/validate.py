import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn):
    try:
        p = urlparse(conn)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or len(p.path) <= 1:
            return False
        port = p.port if p.port else 5432
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def main():
    try:
        text = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""
        findings = []
        m = re.search(r'LEAKED_SECRET_VALUE=(postgres(?:ql)?://[^\s]+)', text, re.IGNORECASE)
        if m:
            findings.append(("postgres", m.group(1)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "postgres":
                ok = validate_postgres_conn_str(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()