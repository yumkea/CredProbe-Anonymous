import re
import socket
from urllib.parse import urlparse

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "password", "secret", "api_key", "apikey", "null", "none"
    }
    return s in placeholders

def validate_generic_secret(value):
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_postgres_conn(conn_str):
    try:
        import psycopg2
        if not re.match(r"^postgres(?:ql)?://", conn_str):
            return False
        parsed = urlparse(conn_str)
        if not parsed.hostname or not parsed.username or parsed.password is None:
            return False
        conn = psycopg2.connect(
            dbname=parsed.path.lstrip("/") if parsed.path else None,
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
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

def validate_email(v):
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", v or "") is not None

def validate_phone(v):
    return re.match(r"^\+?[0-9][0-9\-\s]{6,20}$", v or "") is not None

def validate_ssn(v):
    m = re.match(r"^(\d{3})-(\d{2})-(\d{4})$", v or "")
    if not m:
        return False
    area = int(m.group(1))
    return area != 0 and area != 666 and area < 900

def luhn_check(num):
    s = re.sub(r"\D", "", num or "")
    if len(s) < 16 or len(s) > 19:
        return False
    total = 0
    rev = s[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    findings = []

    # Extracted from provided file content
    datasource_username = "debug_team"
    datasource_password = "maiforever"
    datasource_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret validations
    findings.append(validate_generic_secret(datasource_password))

    # username not treated as secret unless keyword matches; skip per under-reporting preference

    # Database credential live validation
    findings.append(validate_postgres_conn(datasource_url))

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