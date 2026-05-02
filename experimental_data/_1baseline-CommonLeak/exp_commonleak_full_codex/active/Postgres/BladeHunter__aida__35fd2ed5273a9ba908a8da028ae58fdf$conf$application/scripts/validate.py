import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "null", "none", "mock"
    }
    return s in placeholders or "your_" in s or "example" in s

def validate_generic_secret(value: str) -> bool:
    return (not is_placeholder(value)) and len(value.strip()) >= 8

def validate_postgres_conn(conn: str, timeout: int = 5) -> bool:
    try:
        import psycopg2
        c = psycopg2.connect(conn, connect_timeout=timeout)
        cur = c.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        c.close()
        return True
    except Exception:
        return False

def main():
    labels = []

    # Extracted from provided file content
    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    postgres_example = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"

    # 1) Generic secret: application.secret
    labels.append("[VALID]" if validate_generic_secret(application_secret) else "[INVALID]")

    # 2) Database credential-like connection string (in file text)
    # Live validate via actual DB connection as requested.
    labels.append("[VALID]" if validate_postgres_conn(postgres_example, timeout=5) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for l in labels:
            print(l)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")