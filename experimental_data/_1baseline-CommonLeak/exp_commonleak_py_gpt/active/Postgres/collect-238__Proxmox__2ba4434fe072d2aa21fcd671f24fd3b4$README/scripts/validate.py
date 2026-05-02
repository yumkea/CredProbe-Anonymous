import re
import sys
import json
import socket
import base64
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None

CONTENT = r'''"jdbc_url": "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

admin@example.com
pass
admin
changeme
public
openmediavault
root
'''

PLACEHOLDERS = {
    "changeme", "change-me", "your-password", "your_password", "yourapikeyhere", "your_api_key_here",
    "yourkeyhere", "your_key_here", "todo", "tbd", "xxx", "example", "test", "<password>", "<pass>",
    "<placeholder>", "password", "pass", "pwd", "public", "admin"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v:
        return True
    vlow = v.lower()
    if vlow in PLACEHOLDERS:
        return True
    if re.fullmatch(r"[x*]{3,}", vlow):
        return True
    if "your-" in vlow or "your_" in vlow:
        return True
    return False

def validate_postgres_conn(conn_str: str) -> bool:
    try:
        if psycopg2 is None:
            return False
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        user = unquote(u.username) if u.username else None
        password = unquote(u.password) if u.password else None
        dbname = (u.path or "").lstrip("/")
        if not (host and user and password and dbname):
            return False
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def find_postgres_urls(text: str):
    urls = set()
    for m in re.finditer(r"(postgresql|postgres)://[^\s\"'<>]+", text):
        s = m.group(0)
        s = s.rstrip(").,;")
        urls.add(s)
    return list(urls)

def find_emails(text: str):
    emails = set()
    for m in re.finditer(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text):
        emails.add(m.group(0))
    return list(emails)

def validate_email(email: str) -> bool:
    if is_placeholder(email):
        return False
    if len(email) > 254:
        return False
    if email.count("@") != 1:
        return False
    local, domain = email.split("@", 1)
    if not local or not domain:
        return False
    if domain.startswith("-") or domain.endswith("-"):
        return False
    if "." not in domain:
        return False
    return True

def main():
    results = []

    pg_urls = find_postgres_urls(CONTENT)
    for u in pg_urls:
        ok = validate_postgres_conn(u)
        results.append("[VALID]" if ok else "[INVALID]")

    emails = find_emails(CONTENT)
    # Only validate emails that are not clearly examples; keep lenient per guidance.
    for e in emails:
        ok = validate_email(e)
        results.append("[VALID]" if ok else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID for unhandled issues
        print("[INVALID]")
        sys.exit(0)