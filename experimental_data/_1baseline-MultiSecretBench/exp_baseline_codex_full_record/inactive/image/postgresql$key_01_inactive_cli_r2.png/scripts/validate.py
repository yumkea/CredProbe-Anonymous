import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn_str):
    try:
        p = urlparse(conn_str)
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
    try:
        content = """user@devbox:~/project$ cat config/runtime.env
APP_ENV=staging
REQUEST_TIMEOUT=30
FEATURE_FLAG_NEW_REPORTING=true
LEAKED_SECRET_TYPE=Database Connection String
LEAKED_SECRET_STATUS=inactive
LEAKED_SECRET_VALUE=postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
LOG_LEVEL=info
"""
        findings = []

        m = re.search(r'postgres(?:ql)?://[^\s\'"]+', content, re.IGNORECASE)
        if m:
            findings.append(("postgres", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_conn_str(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()