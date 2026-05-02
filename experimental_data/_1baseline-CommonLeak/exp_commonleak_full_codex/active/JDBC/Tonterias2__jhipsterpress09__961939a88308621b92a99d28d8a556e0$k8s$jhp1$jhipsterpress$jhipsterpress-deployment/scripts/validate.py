import socket
from urllib.parse import urlparse

def validate_postgres_conn(uri, timeout=5):
    try:
        parsed = urlparse(uri)
        if parsed.scheme not in ("postgresql", "postgres"):
            return False
        if not parsed.hostname or not parsed.username or parsed.password is None or not parsed.path or len(parsed.path) <= 1:
            return False
        port = parsed.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        try:
            s.connect((parsed.hostname, port))
        finally:
            s.close()
        return True
    except Exception:
        return False

def main():
    try:
        findings = []

        pg_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
        findings.append(validate_postgres_conn(pg_uri))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()