import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

try:
    import psycopg2
except Exception:
    psycopg2 = None

PLACEHOLDER_RE = re.compile(
    r"^(?:x{3,}|<.*?>|your[_-]?(?:api[_-]?key|key|token|password|passwd|pwd|secret|passphrase|credential).*|change(?:me)?|todo|example|test|pass|public|admin|root|openmediavault)?$",
    re.IGNORECASE,
)

def is_placeholder(val: str) -> bool:
    v = (val or "").strip()
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.lower() in {"password", "pwd", "secret", "token", "key"}:
        return True
    return False

def validate_postgres_url(conn_url: str, timeout: float = 5.0) -> bool:
    if psycopg2 is None:
        return False
    try:
        u = urlparse(conn_url)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = u.username
        password = u.password
        dbname = (u.path or "").lstrip("/") or "postgres"
        if not host or not user or password is None or not dbname:
            return False
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=int(max(1, timeout)),
            sslmode="prefer",
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                _ = cur.fetchone()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def validate_email(email: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email.strip()))

def main():
    findings = []

    # Embedded detected secrets/PII from provided file content
    pg_urls = [
        "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb",
        "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb/homeassistant?client_encoding=utf8",
    ]
    emails = [
        "admin@yacht.local",
        "admin@example.com",
    ]

    # Validate PostgreSQL connection strings (live connect + SELECT 1)
    for url in pg_urls:
        try:
            ok = validate_postgres_url(url, timeout=5.0)
            findings.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    # Validate emails (format check)
    for e in emails:
        try:
            ok = validate_email(e)
            findings.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return

    for line in findings:
        sys.stdout.write(line + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unexpected errors
        print("[INVALID]")