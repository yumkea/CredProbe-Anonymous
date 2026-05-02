import re
import base64
import json
import socket
from urllib.parse import urlparse

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "your_key_here", "changeme", "todo", "<placeholder>", "example",
        "test", "password", "secret", "null", "none", "mock"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_generic_secret(value: str) -> bool:
    if not value or is_placeholder(value):
        return False
    return len(value.strip()) >= 8

def validate_postgres_conn(uri: str, timeout: int = 5) -> bool:
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        user = p.username
        pwd = p.password
        db = (p.path or "").lstrip("/")
        if not (host and user is not None and pwd is not None and db):
            return False
        import psycopg2
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            dbname=db,
            connect_timeout=timeout
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def main():
    results = []

    application_secret = "dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL"
    if validate_generic_secret(application_secret):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    postgres_uri = "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
    if validate_postgres_conn(postgres_uri):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")