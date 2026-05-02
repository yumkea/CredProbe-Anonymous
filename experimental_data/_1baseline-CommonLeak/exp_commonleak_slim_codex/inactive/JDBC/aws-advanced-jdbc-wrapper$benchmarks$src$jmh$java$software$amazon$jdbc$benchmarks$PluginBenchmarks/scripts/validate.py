import re
import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri: str) -> str:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return "[INVALID]"
        if not p.username or not p.password or not p.hostname or not p.path or p.path == "/":
            return "[INVALID]"
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            rc = s.connect_ex((p.hostname, port))
        finally:
            s.close()
        return "[VALID]" if rc == 0 else "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    content = """private static final String CONNECTION_STRING = "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb";"""

    m = re.search(r'postgres(?:ql)?://[^\\s"\'<>]+', content, re.IGNORECASE)
    if m:
        findings.append(("postgres_conn", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, value in findings:
        if ftype == "postgres_conn":
            print(validate_postgres_conn(value))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")