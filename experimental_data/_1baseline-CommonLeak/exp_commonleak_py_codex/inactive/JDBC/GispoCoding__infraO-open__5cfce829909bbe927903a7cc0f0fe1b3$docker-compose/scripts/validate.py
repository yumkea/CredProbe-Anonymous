import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.path or p.path == "/":
            return False
        if p.username is None or p.password is None:
            return False
        port = p.port if p.port else 5432
        s = socket.create_connection((p.hostname, port), timeout=5)
        s.close()
        return True
    except Exception:
        return False

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "placeholder", "your_api_key_here"
    }
    return v in placeholders

def main():
    findings = []

    pg_url = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
    if pg_url:
        findings.append(validate_postgres_url(pg_url))

    vars_found = [
        "${POSTGRES_PASSWORD}",
        "${INFRAO_DB}",
        "${INFRAO_ADMIN}",
        "${INFRAO_ADMIN_PASSWORD}",
        "${INFRAO_ADMIN}",
        "${INFRAO_ADMIN_PASSWORD}",
    ]
    var_pattern = re.compile(r"^\$\{[A-Z0-9_]+\}$")
    for v in vars_found:
        if var_pattern.match(v):
            findings.append(False)
        else:
            findings.append((not is_placeholder(v)) and len(v) >= 8)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")