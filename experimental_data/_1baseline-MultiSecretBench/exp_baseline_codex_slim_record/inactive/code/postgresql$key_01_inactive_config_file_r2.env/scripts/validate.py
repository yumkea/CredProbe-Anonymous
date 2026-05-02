import re
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        port = p.port if p.port else 5432
        if not (1 <= int(port) <= 65535):
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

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

        pg_matches = re.findall(r'postgres(?:ql)?://[^\s"\'<>]+', content, flags=re.IGNORECASE)
        for m in pg_matches:
            findings.append(("postgres", m))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "postgres":
                print(validate_postgres_conn(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()