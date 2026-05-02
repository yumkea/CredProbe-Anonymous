import re
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "your_api_key_here"
    }
    return s in placeholders

def validate_postgres_url(url: str) -> bool:
    try:
        import psycopg2
        conn = psycopg2.connect(url, connect_timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def detect_and_validate():
    content = """SQL_URL = postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb/ydumjrcw
CLOUD_NAME = paulsg10
API_KEY = 721966153875552
API_SECRET = oaH3O93G_GGRneNJcp2c975OTiI
"""
    findings = []

    m = re.search(r'^\s*SQL_URL\s*=\s*(\S+)\s*$', content, re.MULTILINE)
    if m:
        sql_url = m.group(1).strip()
        if sql_url.startswith("postgresql://") or sql_url.startswith("postgres://"):
            findings.append(("postgres", sql_url))

    for key in ["API_KEY", "API_SECRET"]:
        m2 = re.search(r'^\s*' + re.escape(key) + r'\s*=\s*(.+?)\s*$', content, re.MULTILINE)
        if m2:
            findings.append(("generic", m2.group(1).strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val in findings:
        try:
            if typ == "postgres":
                print("[VALID]" if validate_postgres_url(val) else "[INVALID]")
            elif typ == "generic":
                print("[VALID]" if validate_generic_secret(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        detect_and_validate()
    except Exception:
        print("[INVALID]")