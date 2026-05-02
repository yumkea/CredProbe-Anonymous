import re
from urllib.parse import urlparse

def validate_postgres_conn(conn_str):
    try:
        p = urlparse(conn_str)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        if p.port is None:
            return False
        return True
    except:
        return False

def main():
    try:
        text = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', text)
        if m:
            val = m.group(1).strip()
            if val.startswith("postgresql://") or val.startswith("postgres://"):
                found.append(("postgres", val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "postgres":
                    print("[VALID]" if validate_postgres_conn(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except:
                print("[INVALID]")
    except:
        print("[INVALID]")

if __name__ == "__main__":
    main()