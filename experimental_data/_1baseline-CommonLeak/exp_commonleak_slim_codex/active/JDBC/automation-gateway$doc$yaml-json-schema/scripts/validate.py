import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None or not p.path or p.path == "/":
            return False
        port = p.port or 5432
        try:
            import psycopg2
            conn = psycopg2.connect(
                host=p.hostname,
                port=port,
                user=p.username,
                password=p.password,
                dbname=p.path.lstrip("/"),
                connect_timeout=5
            )
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def validate_email(s):
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", s) is not None

def validate_phone(s):
    return re.fullmatch(r"(\+?\d{1,3}[- ]?)?\d{6,14}", s) is not None

def validate_address(s):
    keywords = ["省", "市", "区", "县", "路", "街", "号", "Province", "City", "District", "Street", "Road"]
    return sum(1 for k in keywords if k in s) >= 2

def main():
    findings = []

    jdbc_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    findings.append(("postgres", jdbc_url))

    # Validate each finding
    for kind, value in findings:
        try:
            if kind == "postgres":
                print("[VALID]" if validate_postgres_url(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")