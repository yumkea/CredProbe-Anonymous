import re
import json
import base64
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example", "test",
        "your_api_key_here", "replace_me", "none", "null"
    }
    return s in placeholders

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_postgres_url_live(url: str) -> bool:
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

def main():
    findings = []

    # Extracted from file content
    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    postgres_url = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # Generic secret validation
    findings.append(validate_generic_secret(application_secret))

    # Database credential live validation
    findings.append(validate_postgres_url_live(postgres_url))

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