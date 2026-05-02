import re
from urllib.parse import urlparse

def is_placeholder(value):
    v = value.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "dummy", "sample", "none", "null", "undefined"
    }
    return v in placeholders or v.startswith("your_") or "placeholder" in v

def validate_postgres_conn_str(conn_str):
    try:
        if not (conn_str.startswith("postgresql://") or conn_str.startswith("postgres://")):
            return False
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.path or u.path == "/":
            return False
        if not u.username or not u.password:
            return False
        port = u.port if u.port else 5432
        if not (1 <= int(port) <= 65535):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="Database Connection String"
SECRET_STATUS="inactive"
LEAKED_SECRET="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        findings = []

        # Detect PostgreSQL connection string
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            conn = m.group(1).strip()
            findings.append(("postgres", conn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "postgres":
                if is_placeholder(value):
                    print("[INVALID]")
                else:
                    print("[VALID]" if validate_postgres_conn_str(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()