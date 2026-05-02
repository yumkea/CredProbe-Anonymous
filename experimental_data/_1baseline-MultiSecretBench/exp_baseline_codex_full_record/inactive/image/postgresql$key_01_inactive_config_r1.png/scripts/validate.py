import re
from urllib.parse import urlparse
import socket

def validate_postgres_conn_str(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.username or not p.password or not p.hostname or not p.path or len(p.path) <= 1:
            return False
        port = p.port if p.port else 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            s.close()
            return True
        except Exception:
            try:
                s.close()
            except Exception:
                pass
            return False
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        findings = []

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s"\']+', content, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgres", m.strip()))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                ok = validate_postgres_conn_str(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()